"""
GST Rules — now DB-backed.
Rates & weights are stored in the postal_rates table.
GSTRules.set_db(db) is called once at startup from main_window.
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Optional, List, Tuple


class PostalRateRepository:
    """
    CRUD repository for postal_rates table.
    Manages article types, rates, weight ranges and GST flags.
    """

    def __init__(self, db):
        self.db = db

    # ── READ ──────────────────────────────────────────────────────────────────
    def get_all(self, active_only: bool = True) -> list:
        if active_only:
            rows = self.db.execute_query(
                "SELECT * FROM postal_rates WHERE is_active=1 ORDER BY rate")
        else:
            rows = self.db.execute_query(
                "SELECT * FROM postal_rates ORDER BY rate")
        return [dict(r) for r in rows]

    def get_by_id(self, rate_id: int) -> Optional[dict]:
        rows = self.db.execute_query(
            "SELECT * FROM postal_rates WHERE rate_id=?", (rate_id,))
        return dict(rows[0]) if rows else None

    def get_by_rate(self, rate: float) -> Optional[dict]:
        rows = self.db.execute_query(
            "SELECT * FROM postal_rates WHERE rate=? AND is_active=1",
            (round(rate, 2),))
        return dict(rows[0]) if rows else None

    def get_active_rates(self) -> List[Tuple[float, str]]:
        """Returns [(rate, article_type), ...] sorted by rate."""
        rows = self.db.execute_query(
            "SELECT rate, article_type FROM postal_rates "
            "WHERE is_active=1 ORDER BY rate")
        return [(row['rate'], row['article_type']) for row in rows]

    # ── CREATE ────────────────────────────────────────────────────────────────
    def create(self, article_type: str, rate: float,
               weight_from: float, weight_to: float,
               gst_applicable: bool, gst_included: bool,
               description: str = "") -> int:
        return self.db.insert(
            """INSERT INTO postal_rates
               (article_type, rate, weight_from, weight_to,
                gst_applicable, gst_included, description, is_active)
               VALUES (?,?,?,?,?,?,?,1)""",
            (article_type.strip(), round(rate, 2),
             round(weight_from, 2), round(weight_to, 2),
             int(gst_applicable), int(gst_included),
             description.strip()))

    # ── UPDATE ────────────────────────────────────────────────────────────────
    def update(self, rate_id: int, article_type: str, rate: float,
               weight_from: float, weight_to: float,
               gst_applicable: bool, gst_included: bool,
               description: str = "") -> bool:
        rows = self.db.execute_update(
            """UPDATE postal_rates SET
               article_type=?, rate=?, weight_from=?, weight_to=?,
               gst_applicable=?, gst_included=?, description=?,
               updated_at=CURRENT_TIMESTAMP
               WHERE rate_id=?""",
            (article_type.strip(), round(rate, 2),
             round(weight_from, 2), round(weight_to, 2),
             int(gst_applicable), int(gst_included),
             description.strip(), rate_id))
        return rows > 0

    # ── DELETE (soft) ─────────────────────────────────────────────────────────
    def deactivate(self, rate_id: int) -> bool:
        rows = self.db.execute_update(
            "UPDATE postal_rates SET is_active=0, "
            "updated_at=CURRENT_TIMESTAMP WHERE rate_id=?",
            (rate_id,))
        return rows > 0

    def restore(self, rate_id: int) -> bool:
        rows = self.db.execute_update(
            "UPDATE postal_rates SET is_active=1, "
            "updated_at=CURRENT_TIMESTAMP WHERE rate_id=?",
            (rate_id,))
        return rows > 0

    def delete_permanent(self, rate_id: int) -> bool:
        rows = self.db.execute_update(
            "DELETE FROM postal_rates WHERE rate_id=?", (rate_id,))
        return rows > 0


# ─────────────────────────────────────────────────────────────────────────────
class GSTRules:
    """
    GST calculation rules.
    Reads live from postal_rates table when a DB is set;
    falls back to hardcoded dict otherwise (unit-test safe).
    """

    GST_RATE  = Decimal('18.00')
    CGST_RATE = Decimal('9.00')
    SGST_RATE = Decimal('9.00')

    # Class-level DB reference (set once at startup)
    _db = None
    _repo: Optional[PostalRateRepository] = None

    # ── Hardcoded fallback (used when no DB available) ────────────────────────
    _FALLBACK_RULES = {
        Decimal('2.50'):  {'gst_applicable': False, 'gst_included': False,
                           'article_type': 'INLAND LETTER',
                           'weight_from': 0, 'weight_to': 20},
        Decimal('5.90'):  {'gst_applicable': True,  'gst_included': True,
                           'article_type': 'ORDINARY POST',
                           'weight_from': 0, 'weight_to': 50},
        Decimal('6.00'):  {'gst_applicable': True,  'gst_included': True,
                           'article_type': 'ORDINARY POST',
                           'weight_from': 0, 'weight_to': 50},
        Decimal('22.42'): {'gst_applicable': True,  'gst_included': True,
                           'article_type': 'SPEED POST (50g)',
                           'weight_from': 0, 'weight_to': 50},
        Decimal('34.22'): {'gst_applicable': True,  'gst_included': True,
                           'article_type': 'SPEED POST (200g)',
                           'weight_from': 51, 'weight_to': 200},
        Decimal('55.46'): {'gst_applicable': True,  'gst_included': True,
                           'article_type': 'SPEED POST (500g)',
                           'weight_from': 201, 'weight_to': 500},
        Decimal('67.26'): {'gst_applicable': True,  'gst_included': True,
                           'article_type': 'SPEED POST (1kg)',
                           'weight_from': 501, 'weight_to': 1000},
    }

    # ── DB wiring ─────────────────────────────────────────────────────────────
    @classmethod
    def set_db(cls, db):
        """Call once at app startup to connect GSTRules to the live database."""
        cls._db   = db
        cls._repo = PostalRateRepository(db)

    @classmethod
    def _get_rate_info_from_db(cls, rate: float) -> Optional[dict]:
        if cls._repo is None:
            return None
        row = cls._repo.get_by_rate(rate)
        if row is None:
            return None
        return {
            'gst_applicable': bool(row['gst_applicable']),
            'gst_included':   bool(row['gst_included']),
            'article_type':   row['article_type'],
            'weight_from':    row['weight_from'],
            'weight_to':      row['weight_to'],
            'description':    row.get('description', ''),
        }

    # ── Public API (same interface as before) ─────────────────────────────────
    @classmethod
    def get_rate_info(cls, rate: float) -> Optional[dict]:
        info = cls._get_rate_info_from_db(rate)
        if info:
            return info
        # Fallback
        return cls._FALLBACK_RULES.get(Decimal(str(rate)))

    @classmethod
    def get_available_rates(cls) -> List[Tuple[float, str]]:
        """Returns [(rate, article_type), ...] sorted by rate."""
        if cls._repo is not None:
            return cls._repo.get_active_rates()
        return [(float(r), info['article_type'])
                for r, info in sorted(cls._FALLBACK_RULES.items())]

    @classmethod
    def is_gst_applicable(cls, rate: float) -> bool:
        info = cls.get_rate_info(rate)
        return bool(info['gst_applicable']) if info else False

    @classmethod
    def get_article_type(cls, rate: float) -> str:
        info = cls.get_rate_info(rate)
        return info['article_type'] if info else 'UNKNOWN'

    # ── GST calculation (unchanged logic) ─────────────────────────────────────
    @classmethod
    def calculate_gst_breakdown(cls, rate: float, count: int) -> Dict:
        rate_decimal  = Decimal(str(rate))
        count_decimal = Decimal(str(count))
        rate_info     = cls.get_rate_info(rate)

        if not rate_info or not rate_info['gst_applicable']:
            net_value   = rate_decimal
            net_postage = net_value * count_decimal
            return {
                'net_value':      net_value,
                'net_postage':    net_postage,
                'taxable_value':  Decimal('0.00'),
                'cgst':           Decimal('0.00'),
                'sgst':           Decimal('0.00'),
                'gst_round_off':  Decimal('0.00'),
                'total_gst':      Decimal('0.00'),
                'total_value':    net_postage,
                'gst_applicable': False,
                'gst_percentage': Decimal('0.00'),
            }

        gst_multiplier          = Decimal('1.00') + (cls.GST_RATE / Decimal('100'))
        taxable_value_per_item  = rate_decimal / gst_multiplier
        net_value               = taxable_value_per_item
        net_postage             = net_value * count_decimal
        taxable_value           = net_postage

        cgst_raw = taxable_value * (cls.CGST_RATE / Decimal('100'))
        sgst_raw = taxable_value * (cls.SGST_RATE / Decimal('100'))
        cgst     = cls._round(cgst_raw)
        sgst     = cls._round(sgst_raw)

        actual_total   = rate_decimal * count_decimal
        expected_gst   = actual_total - taxable_value
        gst_round_off  = cls._round(expected_gst - (cgst + sgst))
        total_gst      = cgst + sgst + gst_round_off
        total_value    = net_postage + total_gst

        return {
            'net_value':      cls._round(net_value),
            'net_postage':    cls._round(net_postage),
            'taxable_value':  cls._round(taxable_value),
            'cgst':           cgst,
            'sgst':           sgst,
            'gst_round_off':  gst_round_off,
            'total_gst':      cls._round(total_gst),
            'total_value':    cls._round(total_value),
            'gst_applicable': True,
            'gst_percentage': cls.GST_RATE,
        }

    @classmethod
    def _round(cls, amount: Decimal) -> Decimal:
        return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    @classmethod
    def validate_rate(cls, rate: float) -> Tuple[bool, str]:
        info = cls.get_rate_info(rate)
        if info:
            return True, f"Valid rate: {info['article_type']}"
        available = ", ".join([f"₹{r}" for r, _ in cls.get_available_rates()])
        return False, f"Invalid rate. Available rates: {available}"
