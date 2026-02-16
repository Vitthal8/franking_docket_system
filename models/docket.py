"""
Docket data model
"""

from typing import Optional, List
from datetime import datetime, date


class Docket:
    """Docket entity representing a franking transaction"""
    
    def __init__(
        self,
        docket_id: Optional[int] = None,
        docket_number: str = "",
        docket_date: Optional[date] = None,
        customer_id: Optional[int] = None,
        machine_id: Optional[int] = None,
        credit_before: float = 0.0,
        credit_after: float = 0.0,
        total_franking_amount: float = 0.0,
        total_postage: float = 0.0,
        total_gst: float = 0.0,
        gst_round_off: float = 0.0,
        grand_total: float = 0.0,
        total_articles: int = 0,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.docket_id = docket_id
        self.docket_number = docket_number
        self.docket_date = docket_date or date.today()
        self.customer_id = customer_id
        self.machine_id = machine_id
        self.credit_before = credit_before
        self.credit_after = credit_after
        self.total_franking_amount = total_franking_amount
        self.total_postage = total_postage
        self.total_gst = total_gst
        self.gst_round_off = gst_round_off
        self.grand_total = grand_total
        self.total_articles = total_articles
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
        
        # Related entities (not stored in DB, loaded separately)
        self.customer = None
        self.machine = None
        self.articles = []
    
    @classmethod
    def from_db_row(cls, row):
        """Create Docket instance from database row"""
        if row is None:
            return None
        
        # Convert date string to date object
        docket_date = row['docket_date']
        if isinstance(docket_date, str):
            docket_date = datetime.strptime(docket_date, '%Y-%m-%d').date()
        
        return cls(
            docket_id=row['docket_id'],
            docket_number=row['docket_number'],
            docket_date=docket_date,
            customer_id=row['customer_id'],
            machine_id=row['machine_id'],
            credit_before=row['credit_before'],
            credit_after=row['credit_after'],
            total_franking_amount=row['total_franking_amount'],
            total_postage=row['total_postage'],
            total_gst=row['total_gst'],
            gst_round_off=row['gst_round_off'],
            grand_total=row['grand_total'],
            total_articles=row['total_articles'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
    
    def to_dict(self):
        """Convert docket to dictionary"""
        return {
            'docket_id': self.docket_id,
            'docket_number': self.docket_number,
            'docket_date': self.docket_date.isoformat() if self.docket_date else None,
            'customer_id': self.customer_id,
            'machine_id': self.machine_id,
            'credit_before': self.credit_before,
            'credit_after': self.credit_after,
            'total_franking_amount': self.total_franking_amount,
            'total_postage': self.total_postage,
            'total_gst': self.total_gst,
            'gst_round_off': self.gst_round_off,
            'grand_total': self.grand_total,
            'total_articles': self.total_articles,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    def validate(self) -> tuple[bool, str]:
        """
        Validate docket data
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.docket_number.strip():
            return False, "Docket number is required"
        
        if self.customer_id is None:
            return False, "Customer is required"
        
        if self.machine_id is None:
            return False, "Franking machine is required"
        
        if self.credit_before < 0:
            return False, "Credit before cannot be negative"
        
        if self.credit_after < 0:
            return False, "Credit after cannot be negative"
        
        if self.credit_before < self.credit_after:
            return False, "Credit after cannot be greater than credit before"
        
        return True, ""
    
    def calculate_franking_amount(self):
        """Calculate total franking amount from credit meters"""
        self.total_franking_amount = self.credit_before - self.credit_after
    
    def __str__(self):
        """String representation"""
        return f"Docket {self.docket_number} - {self.docket_date}"
    
    def __repr__(self):
        """Debug representation"""
        return f"Docket(id={self.docket_id}, number='{self.docket_number}')"


class DocketRepository:
    """Repository for Docket database operations"""
    
    def __init__(self, db):
        """
        Initialize repository with database connection
        
        Args:
            db: Database instance
        """
        self.db = db
    
    def create(self, docket: Docket) -> int:
        """
        Insert new docket into database
        
        Args:
            docket: Docket instance
            
        Returns:
            Newly created docket ID
        """
        is_valid, error = docket.validate()
        if not is_valid:
            raise ValueError(error)
        
        query = """
            INSERT INTO dockets (
                docket_number, docket_date, customer_id, machine_id,
                credit_before, credit_after, total_franking_amount,
                total_postage, total_gst, gst_round_off, grand_total,
                total_articles
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        try:
            docket_id = self.db.insert(
                query,
                (
                    docket.docket_number,
                    docket.docket_date.isoformat(),
                    docket.customer_id,
                    docket.machine_id,
                    docket.credit_before,
                    docket.credit_after,
                    docket.total_franking_amount,
                    docket.total_postage,
                    docket.total_gst,
                    docket.gst_round_off,
                    docket.grand_total,
                    docket.total_articles
                )
            )
            
            docket.docket_id = docket_id
            return docket_id
        except Exception as e:
            if "UNIQUE constraint failed" in str(e):
                raise ValueError(f"Docket number '{docket.docket_number}' already exists")
            raise
    
    def update(self, docket: Docket) -> bool:
        """
        Update existing docket
        
        Args:
            docket: Docket instance with updated data
            
        Returns:
            True if update successful
        """
        is_valid, error = docket.validate()
        if not is_valid:
            raise ValueError(error)
        
        query = """
            UPDATE dockets SET
                docket_number = ?,
                docket_date = ?,
                customer_id = ?,
                machine_id = ?,
                credit_before = ?,
                credit_after = ?,
                total_franking_amount = ?,
                total_postage = ?,
                total_gst = ?,
                gst_round_off = ?,
                grand_total = ?,
                total_articles = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE docket_id = ?
        """
        
        rows = self.db.execute_update(
            query,
            (
                docket.docket_number,
                docket.docket_date.isoformat(),
                docket.customer_id,
                docket.machine_id,
                docket.credit_before,
                docket.credit_after,
                docket.total_franking_amount,
                docket.total_postage,
                docket.total_gst,
                docket.gst_round_off,
                docket.grand_total,
                docket.total_articles,
                docket.docket_id
            )
        )
        
        return rows > 0
    
    def get_by_id(self, docket_id: int) -> Optional[Docket]:
        """
        Get docket by ID
        
        Args:
            docket_id: Docket ID
            
        Returns:
            Docket instance or None
        """
        query = "SELECT * FROM dockets WHERE docket_id = ?"
        rows = self.db.execute_query(query, (docket_id,))
        
        return Docket.from_db_row(rows[0]) if rows else None
    
    def get_by_number(self, docket_number: str) -> Optional[Docket]:
        """
        Get docket by docket number
        
        Args:
            docket_number: Docket number
            
        Returns:
            Docket instance or None
        """
        query = "SELECT * FROM dockets WHERE docket_number = ?"
        rows = self.db.execute_query(query, (docket_number,))
        
        return Docket.from_db_row(rows[0]) if rows else None
    
    def get_all(self, limit: Optional[int] = None) -> List[Docket]:
        """
        Get all dockets
        
        Args:
            limit: Maximum number of dockets to return
            
        Returns:
            List of Docket instances
        """
        if limit:
            query = "SELECT * FROM dockets ORDER BY docket_date DESC, docket_id DESC LIMIT ?"
            rows = self.db.execute_query(query, (limit,))
        else:
            query = "SELECT * FROM dockets ORDER BY docket_date DESC, docket_id DESC"
            rows = self.db.execute_query(query)
        
        return [Docket.from_db_row(row) for row in rows]
    
    def get_by_date(self, docket_date: date) -> List[Docket]:
        """
        Get dockets for a specific date
        
        Args:
            docket_date: Date to filter by
            
        Returns:
            List of Docket instances
        """
        query = "SELECT * FROM dockets WHERE docket_date = ? ORDER BY docket_id"
        rows = self.db.execute_query(query, (docket_date.isoformat(),))
        
        return [Docket.from_db_row(row) for row in rows]
    
    def get_by_customer(self, customer_id: int, limit: Optional[int] = None) -> List[Docket]:
        """
        Get dockets for a specific customer
        
        Args:
            customer_id: Customer ID
            limit: Maximum number of dockets to return
            
        Returns:
            List of Docket instances
        """
        if limit:
            query = """
                SELECT * FROM dockets 
                WHERE customer_id = ? 
                ORDER BY docket_date DESC, docket_id DESC 
                LIMIT ?
            """
            rows = self.db.execute_query(query, (customer_id, limit))
        else:
            query = """
                SELECT * FROM dockets 
                WHERE customer_id = ? 
                ORDER BY docket_date DESC, docket_id DESC
            """
            rows = self.db.execute_query(query, (customer_id,))
        
        return [Docket.from_db_row(row) for row in rows]
    
    def get_by_machine(self, machine_id: int, limit: Optional[int] = None) -> List[Docket]:
        """
        Get dockets for a specific machine
        
        Args:
            machine_id: Machine ID
            limit: Maximum number of dockets to return
            
        Returns:
            List of Docket instances
        """
        if limit:
            query = """
                SELECT * FROM dockets 
                WHERE machine_id = ? 
                ORDER BY docket_date DESC, docket_id DESC 
                LIMIT ?
            """
            rows = self.db.execute_query(query, (machine_id, limit))
        else:
            query = """
                SELECT * FROM dockets 
                WHERE machine_id = ? 
                ORDER BY docket_date DESC, docket_id DESC
            """
            rows = self.db.execute_query(query, (machine_id,))
        
        return [Docket.from_db_row(row) for row in rows]
    
    def get_date_range(self, start_date: date, end_date: date) -> List[Docket]:
        """
        Get dockets within a date range
        
        Args:
            start_date: Start date (inclusive)
            end_date: End date (inclusive)
            
        Returns:
            List of Docket instances
        """
        query = """
            SELECT * FROM dockets 
            WHERE docket_date BETWEEN ? AND ?
            ORDER BY docket_date DESC, docket_id DESC
        """
        rows = self.db.execute_query(
            query, 
            (start_date.isoformat(), end_date.isoformat())
        )
        
        return [Docket.from_db_row(row) for row in rows]
    
    def delete(self, docket_id: int) -> bool:
        """
        Delete docket (and cascade delete articles)
        
        Args:
            docket_id: Docket ID
            
        Returns:
            True if delete successful
        """
        query = "DELETE FROM dockets WHERE docket_id = ?"
        rows = self.db.execute_update(query, (docket_id,))
        return rows > 0
