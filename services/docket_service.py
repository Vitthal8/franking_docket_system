"""
Docket Service
Handles all business logic for docket management
"""

from datetime import date, datetime
from typing import List, Dict, Optional, Tuple
from decimal import Decimal

from config.database import Database, SettingsManager
from models.docket import Docket, DocketRepository
from models.article import Article, ArticleRepository
from models.customer import CustomerRepository
from models.machine import FrankingMachineRepository
from services.gst_calculator import GSTCalculator


class DocketService:
    """
    Service class for managing dockets
    Handles creation, updating, and retrieval of dockets with full business logic
    """
    
    def __init__(self, database: Database):
        """
        Initialize service with database connection
        
        Args:
            database: Database instance
        """
        self.db = database
        self.docket_repo = DocketRepository(database)
        self.article_repo = ArticleRepository(database)
        self.customer_repo = CustomerRepository(database)
        self.machine_repo = FrankingMachineRepository(database)
        self.settings     = SettingsManager(database)
    
    def create_docket(
        self,
        customer_id: int,
        machine_id: int,
        credit_before: float,
        credit_after: float,
        article_data: List[Dict],
        docket_date: Optional[date] = None
    ) -> Tuple[bool, str, Optional[Docket]]:
        """
        Create a new docket with articles
        
        Args:
            customer_id: Customer ID
            machine_id: Franking machine ID
            credit_before: Credit meter before franking
            credit_after: Credit meter after franking
            article_data: List of article dictionaries with 'rate', 'count', 'weight'
            docket_date: Docket date (default: today)
            
        Returns:
            Tuple of (success, message, docket)
        """
        try:
            # Validate customer and machine exist
            customer = self.customer_repo.get_by_id(customer_id)
            if not customer:
                return False, f"Customer ID {customer_id} not found", None
            
            machine = self.machine_repo.get_by_id(machine_id)
            if not machine:
                return False, f"Machine ID {machine_id} not found", None
            
            # Use today if no date provided
            if docket_date is None:
                docket_date = date.today()
            
            # Generate docket number (plain sequential number from settings)
            docket_number = self.settings.next_docket_number()
            
            # Get machine's current running meter state
            machine = self.machine_repo.get_by_id(machine_id)
            running_cm      = credit_before            # user-entered credit before
            running_asc     = machine.ascending_meter  # machine's stored ascending meter
            running_dispatch = machine.dispatch_count   # machine's stored dispatch count

            # Create article objects with GST calculations + per-row meter values
            articles = []
            for item in article_data:
                calc = GSTCalculator.calculate_article_gst(
                    item['rate'], item['count'], item['weight'])
                row_postage = calc['total_value']   # amount deducted this row

                # Per-row meter snapshot
                cm_before_row  = running_cm
                cm_after_row   = round(running_cm - row_postage, 2)
                asc_before_row = running_asc
                asc_after_row  = round(running_asc + row_postage, 2)
                running_dispatch += 1
                dispatch_no_row  = running_dispatch

                # Advance running values for next row
                running_cm  = cm_after_row
                running_asc = asc_after_row

                article = GSTCalculator.create_article_from_input(
                    rate=item['rate'],
                    count=item['count'],
                    weight=item['weight'],
                    cm_before=cm_before_row,
                    cm_after=cm_after_row,
                    asc_before=asc_before_row,
                    asc_after=asc_after_row,
                    dispatch_no=dispatch_no_row,
                )
                articles.append(article)
            
            # Calculate docket totals
            totals = GSTCalculator.calculate_docket_totals(articles)
            
            # Create docket
            docket = Docket(
                docket_number=docket_number,
                docket_date=docket_date,
                customer_id=customer_id,
                machine_id=machine_id,
                credit_before=credit_before,
                credit_after=credit_after,
                total_postage=totals['total_postage'],
                total_gst=totals['total_gst'],
                gst_round_off=totals['total_gst_round_off'],
                grand_total=totals['grand_total'],
                total_articles=totals['total_article_count']
            )
            
            # Calculate franking amount
            docket.calculate_franking_amount()
            
            # Validate franking amount matches
            is_valid, msg, diff = GSTCalculator.validate_franking_amount(
                credit_before, credit_after, articles
            )
            
            if not is_valid and diff > 1.0:  # Allow up to ₹1 difference
                return False, f"Franking validation failed: {msg}", None
            
            # Begin transaction
            self.db.begin_transaction()
            
            try:
                # Insert docket
                docket_id = self.docket_repo.create(docket)
                
                # Insert articles
                for article in articles:
                    article.docket_id = docket_id
                    self.article_repo.create(article)
                
                # Update daily summary
                self._update_daily_summary(docket_date)
                
                # Update machine running meters after docket saved
                self.machine_repo.update_after_docket(
                    machine_id=machine_id,
                    credit_before=credit_before,
                    credit_after=running_cm,
                    ascending_meter=running_asc,
                    dispatch_count=running_dispatch,
                    docket_number=docket_number,
                )

                # Commit transaction
                self.db.commit()

                # Reload docket with articles
                docket = self.get_docket_with_details(docket_id)

                return True, f"Docket {docket_number} created successfully", docket
                
            except Exception as e:
                self.db.rollback()
                raise e
        
        except Exception as e:
            return False, f"Error creating docket: {str(e)}", None
    
    def get_docket_with_details(self, docket_id: int) -> Optional[Docket]:
        """
        Get docket with all related details (customer, machine, articles)
        
        Args:
            docket_id: Docket ID
            
        Returns:
            Docket with related entities loaded
        """
        docket = self.docket_repo.get_by_id(docket_id)
        
        if docket:
            docket.customer = self.customer_repo.get_by_id(docket.customer_id)
            docket.machine = self.machine_repo.get_by_id(docket.machine_id)
            docket.articles = self.article_repo.get_by_docket(docket_id)
        
        return docket
    
    def get_docket_by_number(self, docket_number: str) -> Optional[Docket]:
        """
        Get docket by docket number with all details
        
        Args:
            docket_number: Docket number
            
        Returns:
            Docket with related entities loaded
        """
        docket = self.docket_repo.get_by_number(docket_number)
        
        if docket:
            docket.customer = self.customer_repo.get_by_id(docket.customer_id)
            docket.machine = self.machine_repo.get_by_id(docket.machine_id)
            docket.articles = self.article_repo.get_by_docket(docket.docket_id)
        
        return docket
    
    def get_dockets_for_date(self, docket_date: date) -> List[Docket]:
        """
        Get all dockets for a specific date with details
        
        Args:
            docket_date: Date to filter by
            
        Returns:
            List of dockets with details
        """
        dockets = self.docket_repo.get_by_date(docket_date)
        
        for docket in dockets:
            docket.customer = self.customer_repo.get_by_id(docket.customer_id)
            docket.machine = self.machine_repo.get_by_id(docket.machine_id)
            docket.articles = self.article_repo.get_by_docket(docket.docket_id)
        
        return dockets
    
    def get_recent_dockets(self, limit: int = 20) -> List[Docket]:
        """
        Get recent dockets
        
        Args:
            limit: Maximum number of dockets
            
        Returns:
            List of recent dockets with details
        """
        dockets = self.docket_repo.get_all(limit=limit)
        
        for docket in dockets:
            docket.customer = self.customer_repo.get_by_id(docket.customer_id)
            docket.machine = self.machine_repo.get_by_id(docket.machine_id)
            # Don't load articles for list view (performance)
        
        return dockets
    
    def get_daily_docket_count(self, docket_date: Optional[date] = None) -> int:
        """
        Get count of dockets for a specific date
        
        Args:
            docket_date: Date (default: today)
            
        Returns:
            Number of dockets
        """
        if docket_date is None:
            docket_date = date.today()
        
        return self.db.get_daily_docket_count(docket_date.isoformat())
    
    def get_daily_summary(self, docket_date: Optional[date] = None) -> Dict:
        """
        Get daily summary statistics
        
        Args:
            docket_date: Date (default: today)
            
        Returns:
            Dictionary with daily statistics
        """
        if docket_date is None:
            docket_date = date.today()
        
        query = """
            SELECT 
                COUNT(*) as total_dockets,
                SUM(total_articles) as total_articles,
                SUM(total_postage) as total_postage,
                SUM(total_gst) as total_gst,
                SUM(grand_total) as grand_total
            FROM dockets
            WHERE docket_date = ?
        """
        
        result = self.db.execute_query(query, (docket_date.isoformat(),))
        
        if result and result[0]['total_dockets']:
            return {
                'date': docket_date,
                'total_dockets': result[0]['total_dockets'] or 0,
                'total_articles': result[0]['total_articles'] or 0,
                'total_postage': result[0]['total_postage'] or 0.0,
                'total_gst': result[0]['total_gst'] or 0.0,
                'grand_total': result[0]['grand_total'] or 0.0
            }
        else:
            return {
                'date': docket_date,
                'total_dockets': 0,
                'total_articles': 0,
                'total_postage': 0.0,
                'total_gst': 0.0,
                'grand_total': 0.0
            }
    
    def get_customer_summary(self, customer_id: int, start_date: date, end_date: date) -> Dict:
        """
        Get summary for a customer over a date range
        
        Args:
            customer_id: Customer ID
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary with customer statistics
        """
        query = """
            SELECT 
                COUNT(*) as total_dockets,
                SUM(total_articles) as total_articles,
                SUM(total_postage) as total_postage,
                SUM(total_gst) as total_gst,
                SUM(grand_total) as grand_total
            FROM dockets
            WHERE customer_id = ?
            AND docket_date BETWEEN ? AND ?
        """
        
        result = self.db.execute_query(
            query, 
            (customer_id, start_date.isoformat(), end_date.isoformat())
        )
        
        customer = self.customer_repo.get_by_id(customer_id)
        
        if result and result[0]['total_dockets']:
            return {
                'customer': customer,
                'start_date': start_date,
                'end_date': end_date,
                'total_dockets': result[0]['total_dockets'] or 0,
                'total_articles': result[0]['total_articles'] or 0,
                'total_postage': result[0]['total_postage'] or 0.0,
                'total_gst': result[0]['total_gst'] or 0.0,
                'grand_total': result[0]['grand_total'] or 0.0
            }
        else:
            return {
                'customer': customer,
                'start_date': start_date,
                'end_date': end_date,
                'total_dockets': 0,
                'total_articles': 0,
                'total_postage': 0.0,
                'total_gst': 0.0,
                'grand_total': 0.0
            }
    
    def search_dockets(self, search: str = "", date_from: str = "", date_to: str = "",
                      machine_id: int = None, customer_id: int = None,
                      limit: int = 200) -> List[Docket]:
        """Flexible search with optional filters."""
        conditions = []
        params = []
        if search:
            conditions.append("(d.docket_number LIKE ? OR c.customer_name LIKE ?)")
            params += [f"%{search}%", f"%{search}%"]
        if date_from:
            conditions.append("d.docket_date >= ?"); params.append(date_from)
        if date_to:
            conditions.append("d.docket_date <= ?"); params.append(date_to)
        if machine_id:
            conditions.append("d.machine_id = ?"); params.append(machine_id)
        if customer_id:
            conditions.append("d.customer_id = ?"); params.append(customer_id)
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        query = f"""
            SELECT d.* FROM dockets d
            LEFT JOIN customers c ON d.customer_id = c.customer_id
            {where}
            ORDER BY d.docket_date DESC, d.docket_id DESC
            LIMIT {limit}
        """
        rows = self.db.execute_query(query, tuple(params))
        dockets = [self._row_to_docket(r) for r in rows]
        for dk in dockets:
            dk.customer = self.customer_repo.get_by_id(dk.customer_id)
            dk.machine  = self.machine_repo.get_by_id(dk.machine_id)
        return dockets

    def get_range_summary(self, date_from: str, date_to: str,
                          machine_id: int = None) -> dict:
        """Aggregate summary for a date range, optionally filtered by machine."""
        params = [date_from, date_to]
        mach_filter = ""
        if machine_id:
            mach_filter = "AND machine_id = ?"; params.append(machine_id)
        row = self.db.execute_query(f"""
            SELECT COUNT(*) total_dockets,
                   COALESCE(SUM(total_articles),0) total_articles,
                   COALESCE(SUM(total_postage),0)  total_postage,
                   COALESCE(SUM(total_gst),0)      total_gst,
                   COALESCE(SUM(grand_total),0)    grand_total
            FROM dockets
            WHERE docket_date BETWEEN ? AND ? {mach_filter}
        """, tuple(params))[0]
        return dict(row)

    def get_machine_summary(self, date_from: str, date_to: str) -> list:
        """Per-machine breakdown for a date range."""
        rows = self.db.execute_query("""
            SELECT m.machine_code, m.machine_name,
                   COUNT(*)                        total_dockets,
                   COALESCE(SUM(d.total_articles),0) total_articles,
                   COALESCE(SUM(d.grand_total),0)  grand_total,
                   COALESCE(SUM(d.total_postage),0) total_postage,
                   COALESCE(SUM(d.total_gst),0)    total_gst
            FROM dockets d
            JOIN franking_machines m ON d.machine_id = m.machine_id
            WHERE d.docket_date BETWEEN ? AND ?
            GROUP BY d.machine_id ORDER BY grand_total DESC
        """, (date_from, date_to))
        return [dict(r) for r in rows]

    def get_customer_range_summary(self, date_from: str, date_to: str) -> list:
        """Per-customer breakdown for a date range."""
        rows = self.db.execute_query("""
            SELECT c.customer_name,
                   COUNT(*)                        total_dockets,
                   COALESCE(SUM(d.total_articles),0) total_articles,
                   COALESCE(SUM(d.grand_total),0)  grand_total,
                   COALESCE(SUM(d.total_postage),0) total_postage,
                   COALESCE(SUM(d.total_gst),0)    total_gst
            FROM dockets d
            JOIN customers c ON d.customer_id = c.customer_id
            WHERE d.docket_date BETWEEN ? AND ?
            GROUP BY d.customer_id ORDER BY grand_total DESC
        """, (date_from, date_to))
        return [dict(r) for r in rows]

    def _row_to_docket(self, row):
        from models.docket import Docket
        from datetime import date as date_cls
        d = Docket.__new__(Docket)
        for k in row.keys():
            setattr(d, k, row[k])
        if isinstance(d.docket_date, str):
            d.docket_date = date_cls.fromisoformat(d.docket_date)
        d.articles = []
        d.customer = None
        d.machine  = None
        if not hasattr(d, 'total_franking_amount'):
            d.total_franking_amount = getattr(d, 'grand_total', 0)
        return d

    def update_docket(
        self,
        docket_id: int,
        customer_id: int,
        credit_before: float,
        credit_after: float,
        article_data: List[Dict],
        docket_date = None,
    ) -> Tuple[bool, str, Optional[Docket]]:
        """
        Edit an existing docket — replaces all article rows and recalculates
        meter snapshots and machine state from scratch for this docket.
        The docket_number and machine_id are preserved unchanged.
        """
        try:
            docket = self.docket_repo.get_by_id(docket_id)
            if not docket:
                return False, f"Docket {docket_id} not found", None

            machine_id = docket.machine_id

            if docket_date is None:
                docket_date = docket.docket_date

            # ── Find the meter state BEFORE this docket ─────────────────────
            # (same logic as delete rollback — the state from the previous docket)
            prev_rows = self.db.execute_query(
                """SELECT docket_id FROM dockets
                   WHERE machine_id=? AND docket_id < ?
                   ORDER BY docket_id DESC LIMIT 1""",
                (machine_id, docket_id)
            )
            if prev_rows:
                prev_arts = self.article_repo.get_by_docket(prev_rows[0]['docket_id'])
                if prev_arts:
                    running_asc      = prev_arts[-1].asc_after
                    running_dispatch = prev_arts[-1].dispatch_no
                else:
                    m = self.machine_repo.get_by_id(machine_id)
                    running_asc = m.ascending_meter; running_dispatch = m.dispatch_count
            else:
                # This is the first docket — use original machine meters minus
                # current docket contribution to get pre-docket state.
                # We re-read the first article's asc_before as the true starting point.
                old_arts = self.article_repo.get_by_docket(docket_id)
                if old_arts:
                    running_asc      = old_arts[0].asc_before
                    running_dispatch = old_arts[0].dispatch_no - 1
                else:
                    m = self.machine_repo.get_by_id(machine_id)
                    running_asc = m.ascending_meter; running_dispatch = m.dispatch_count

            # ── Recalculate article rows with new data ───────────────────────
            running_cm = credit_before
            articles   = []
            for item in article_data:
                calc        = GSTCalculator.calculate_article_gst(item['rate'], item['count'], item['weight'])
                row_postage = calc['total_value']
                running_dispatch += 1
                article = GSTCalculator.create_article_from_input(
                    rate=item['rate'], count=item['count'], weight=item['weight'],
                    cm_before=running_cm,
                    cm_after=round(running_cm - row_postage, 2),
                    asc_before=running_asc,
                    asc_after=round(running_asc + row_postage, 2),
                    dispatch_no=running_dispatch,
                )
                running_cm  = article.cm_after
                running_asc = article.asc_after
                articles.append(article)

            totals = GSTCalculator.calculate_docket_totals(articles)

            self.db.begin_transaction()
            try:
                # Delete old articles
                self.article_repo.delete_by_docket(docket_id)

                # Update docket header
                from models.docket import Docket as DocketModel
                docket.customer_id          = customer_id
                docket.docket_date          = docket_date
                docket.credit_before        = credit_before
                docket.credit_after         = running_cm
                docket.total_postage        = totals['total_postage']
                docket.total_gst            = totals['total_gst']
                docket.gst_round_off        = totals['total_gst_round_off']
                docket.grand_total          = totals['grand_total']
                docket.total_articles       = totals['total_article_count']
                docket.total_franking_amount = credit_before - running_cm
                self.docket_repo.update(docket)

                # Insert new articles
                for a in articles:
                    a.docket_id = docket_id
                    self.article_repo.create(a)

                # Update daily summary
                self._update_daily_summary(docket_date)

                # Update machine meters from this docket forward
                # Find if there are later dockets for the same machine
                later = self.db.execute_query(
                    """SELECT docket_id FROM dockets
                       WHERE machine_id=? AND docket_id > ?
                       ORDER BY docket_id ASC""",
                    (machine_id, docket_id)
                )
                if later:
                    # Cascade: recompute meters for all later dockets
                    for row in later:
                        later_arts = self.article_repo.get_by_docket(row['docket_id'])
                        if not later_arts: continue
                        later_docket = self.docket_repo.get_by_id(row['docket_id'])
                        lrun_cm  = running_cm
                        lrun_asc = running_asc
                        lrun_d   = running_dispatch
                        new_arts = []
                        for la in later_arts:
                            lrun_d += 1
                            postage = la.total_value
                            la.cm_before  = lrun_cm
                            la.cm_after   = round(lrun_cm - postage, 2)
                            la.asc_before = lrun_asc
                            la.asc_after  = round(lrun_asc + postage, 2)
                            la.dispatch_no = lrun_d
                            lrun_cm  = la.cm_after
                            lrun_asc = la.asc_after
                            new_arts.append(la)
                        # Re-save articles for this later docket
                        self.article_repo.delete_by_docket(row['docket_id'])
                        for la in new_arts:
                            self.article_repo.create(la)
                        running_cm  = lrun_cm
                        running_asc = lrun_asc
                        running_dispatch = lrun_d
                        # update later docket credit values too
                        later_docket.credit_after = running_cm
                        self.docket_repo.update(later_docket)

                # Update machine to final state
                self.machine_repo.update_after_docket(
                    machine_id=machine_id,
                    credit_before=credit_before,
                    credit_after=running_cm,
                    ascending_meter=running_asc,
                    dispatch_count=running_dispatch,
                    docket_number=docket.docket_number,
                )

                self.db.commit()
                docket = self.get_docket_with_details(docket_id)
                return True, f"Docket {docket.docket_number} updated successfully", docket

            except Exception as e:
                self.db.rollback()
                raise e

        except Exception as e:
            return False, f"Error updating docket: {str(e)}", None

    def delete_docket(self, docket_id: int) -> Tuple[bool, str]:
        """
        Delete a docket and its articles.
        Also rolls back the machine meter to the state BEFORE this docket,
        by finding the previous docket for the same machine.
        """
        try:
            docket = self.docket_repo.get_by_id(docket_id)
            if not docket:
                return False, f"Docket ID {docket_id} not found"

            machine_id = docket.machine_id

            self.db.begin_transaction()
            try:
                # ── Find the previous docket for this machine (before this one) ──
                prev_rows = self.db.execute_query(
                    """SELECT docket_id, credit_before, credit_after
                       FROM dockets
                       WHERE machine_id = ? AND docket_id < ?
                       ORDER BY docket_id DESC LIMIT 1""",
                    (machine_id, docket_id)
                )

                # ── Roll back machine meters ──────────────────────────────────
                if prev_rows:
                    # Restore to end-of-previous-docket state
                    prev = prev_rows[0]
                    # Re-read article rows of prev docket for asc_meter + dispatch
                    prev_arts = self.article_repo.get_by_docket(prev['docket_id'])
                    if prev_arts:
                        last_a = prev_arts[-1]
                        self.machine_repo.update_after_docket(
                            machine_id=machine_id,
                            credit_before=prev['credit_before'],
                            credit_after=last_a.cm_after,
                            ascending_meter=last_a.asc_after,
                            dispatch_count=last_a.dispatch_no,
                            docket_number=self.docket_repo.get_by_id(
                                prev['docket_id']).docket_number,
                        )
                    else:
                        # prev docket has no articles somehow — use credit values
                        self.db.execute_update(
                            """UPDATE franking_machines SET
                               credit_before_franking=?, credit_after_franking=?,
                               updated_at=CURRENT_TIMESTAMP WHERE machine_id=?""",
                            (prev['credit_before'], prev['credit_after'], machine_id)
                        )
                else:
                    # This was the FIRST docket for this machine —
                    # restore to the docket's own credit_before
                    self.db.execute_update(
                        """UPDATE franking_machines SET
                           credit_before_franking=?,
                           credit_after_franking=?,
                           credit_meter_before=?,
                           credit_meter_after=?,
                           last_docket_store=NULL,
                           updated_at=CURRENT_TIMESTAMP
                           WHERE machine_id=?""",
                        (docket.credit_before, docket.credit_before,
                         docket.credit_before, docket.credit_before,
                         machine_id)
                    )

                # ── Delete articles + docket ──────────────────────────────────
                self.article_repo.delete_by_docket(docket_id)
                self.docket_repo.delete(docket_id)
                self._update_daily_summary(docket.docket_date)

                self.db.commit()
                return True, f"Docket {docket.docket_number} deleted successfully"

            except Exception as e:
                self.db.rollback()
                raise e

        except Exception as e:
            return False, f"Error deleting docket: {str(e)}"
    
    def _update_daily_summary(self, docket_date: date):
        """
        Update daily summary table for a specific date
        
        Args:
            docket_date: Date to update summary for
        """
        summary = self.get_daily_summary(docket_date)
        
        # Check if summary exists
        check_query = "SELECT summary_id FROM daily_summary WHERE summary_date = ?"
        existing = self.db.execute_query(check_query, (docket_date.isoformat(),))
        
        if existing:
            # Update existing
            update_query = """
                UPDATE daily_summary SET
                    total_dockets = ?,
                    total_articles = ?,
                    total_postage = ?,
                    total_gst = ?,
                    grand_total = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE summary_date = ?
            """
            self.db.execute_update(
                update_query,
                (
                    summary['total_dockets'],
                    summary['total_articles'],
                    summary['total_postage'],
                    summary['total_gst'],
                    summary['grand_total'],
                    docket_date.isoformat()
                )
            )
        else:
            # Insert new
            insert_query = """
                INSERT INTO daily_summary (
                    summary_date, total_dockets, total_articles,
                    total_postage, total_gst, grand_total
                ) VALUES (?, ?, ?, ?, ?, ?)
            """
            self.db.insert(
                insert_query,
                (
                    docket_date.isoformat(),
                    summary['total_dockets'],
                    summary['total_articles'],
                    summary['total_postage'],
                    summary['total_gst'],
                    summary['grand_total']
                )
            )
