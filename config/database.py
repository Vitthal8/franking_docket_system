"""
Database configuration and schema management
Includes postal_rates table for CRUD management of rates and weights
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List


class Database:
    """Database manager for SQLite operations"""

    def __init__(self, db_path: str = "database/franking.db"):
        if os.path.dirname(db_path):
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None
        self._connect()
        self._create_tables()
        self._migrate_tables()
        self._seed_rates()

    def _connect(self):
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.cursor = self.conn.cursor()

    # ── Schema ────────────────────────────────────────────────────────────────
    def _create_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name    TEXT NOT NULL,
                customer_address TEXT NOT NULL,
                contact_person   TEXT,
                phone_number     TEXT,
                email            TEXT,
                gst_number       TEXT,
                is_active        INTEGER DEFAULT 1,
                created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS franking_machines (
                machine_id              INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_code            TEXT UNIQUE NOT NULL,
                machine_name            TEXT NOT NULL,
                location                TEXT,
                licensee_name           TEXT NOT NULL,
                license_id              TEXT NOT NULL,
                window_ticket_count     INTEGER DEFAULT 0,
                last_docket_store       TEXT    DEFAULT "",
                credit_meter_before     REAL    DEFAULT 0.0,
                credit_meter_after      REAL    DEFAULT 0.0,
                credit_before_franking  REAL    DEFAULT 0.0,
                credit_after_franking   REAL    DEFAULT 0.0,
                ascending_meter         REAL    DEFAULT 0.0,
                dispatch_count          INTEGER DEFAULT 0,
                gst_number              TEXT    DEFAULT '',
                is_active               INTEGER DEFAULT 1,
                created_at              TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at              TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS dockets (
                docket_id             INTEGER PRIMARY KEY AUTOINCREMENT,
                docket_number         TEXT UNIQUE NOT NULL,
                docket_date           DATE NOT NULL,
                customer_id           INTEGER NOT NULL,
                machine_id            INTEGER NOT NULL,
                credit_before         REAL NOT NULL,
                credit_after          REAL NOT NULL,
                total_franking_amount REAL NOT NULL,
                total_postage         REAL NOT NULL,
                total_gst             REAL NOT NULL,
                gst_round_off         REAL DEFAULT 0.0,
                grand_total           REAL NOT NULL,
                total_articles        INTEGER DEFAULT 0,
                created_at            TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at            TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY (machine_id)  REFERENCES franking_machines(machine_id)
            )''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS docket_articles (
                article_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                docket_id       INTEGER NOT NULL,
                article_type    TEXT NOT NULL,
                article_rate    REAL NOT NULL,
                article_count   INTEGER NOT NULL,
                weight_grams    INTEGER NOT NULL,
                net_value       REAL NOT NULL,
                net_postage     REAL NOT NULL,
                gst_applicable  INTEGER DEFAULT 0,
                gst_percentage  REAL DEFAULT 0.0,
                taxable_value   REAL DEFAULT 0.0,
                cgst            REAL DEFAULT 0.0,
                sgst            REAL DEFAULT 0.0,
                gst_round_off   REAL DEFAULT 0.0,
                total_gst       REAL NOT NULL,
                total_value     REAL NOT NULL,
                cm_before       REAL    DEFAULT 0.0,
                cm_after        REAL    DEFAULT 0.0,
                asc_before      REAL    DEFAULT 0.0,
                asc_after       REAL    DEFAULT 0.0,
                dispatch_no     INTEGER DEFAULT 0,
                created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (docket_id) REFERENCES dockets(docket_id) ON DELETE CASCADE
            )''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_summary (
                summary_id    INTEGER PRIMARY KEY AUTOINCREMENT,
                summary_date  DATE UNIQUE NOT NULL,
                total_dockets INTEGER DEFAULT 0,
                total_articles INTEGER DEFAULT 0,
                total_postage  REAL DEFAULT 0.0,
                total_gst      REAL DEFAULT 0.0,
                grand_total    REAL DEFAULT 0.0,
                created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''')

        # ── postal_rates table (NEW) ──────────────────────────────────────────
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS postal_rates (
                rate_id         INTEGER PRIMARY KEY AUTOINCREMENT,
                article_type    TEXT NOT NULL,
                rate            REAL NOT NULL,
                weight_from     REAL DEFAULT 0,
                weight_to       REAL DEFAULT 0,
                gst_applicable  INTEGER DEFAULT 0,
                gst_included    INTEGER DEFAULT 0,
                description     TEXT DEFAULT "",
                is_active       INTEGER DEFAULT 1,
                created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''')

        # Indexes
        for sql in [
            "CREATE INDEX IF NOT EXISTS idx_dockets_date     ON dockets(docket_date)",
            "CREATE INDEX IF NOT EXISTS idx_dockets_customer ON dockets(customer_id)",
            "CREATE INDEX IF NOT EXISTS idx_dockets_machine  ON dockets(machine_id)",
            "CREATE INDEX IF NOT EXISTS idx_articles_docket  ON docket_articles(docket_id)",
            "CREATE INDEX IF NOT EXISTS idx_rates_rate       ON postal_rates(rate)",
        ]:
            self.cursor.execute(sql)

        self.conn.commit()

    # ── Migration: add new columns to older databases ─────────────────────────
    def _migrate_tables(self):
        """Safe ALTER TABLE — adds missing columns without data loss."""
        # franking_machines
        existing_fm = {row[1] for row in
                       self.cursor.execute(
                           "PRAGMA table_info(franking_machines)").fetchall()}
        for col, defn in {
            "last_docket_store":      "TEXT    DEFAULT ''",
            "credit_meter_before":    "REAL    DEFAULT 0.0",
            "credit_meter_after":     "REAL    DEFAULT 0.0",
            "credit_before_franking": "REAL    DEFAULT 0.0",
            "credit_after_franking":  "REAL    DEFAULT 0.0",
            "gst_number":             "TEXT    DEFAULT ''",
            "ascending_meter":        "REAL    DEFAULT 0.0",
            "dispatch_count":         "INTEGER DEFAULT 0",
            "ascending_meter":        "REAL    DEFAULT 0.0",
            "dispatch_count":         "INTEGER DEFAULT 0",
        }.items():
            if col not in existing_fm:
                self.cursor.execute(
                    f"ALTER TABLE franking_machines ADD COLUMN {col} {defn}")

        # docket_articles
        existing_da = {row[1] for row in
                       self.cursor.execute(
                           "PRAGMA table_info(docket_articles)").fetchall()}
        for col, defn in {
            "cm_before":   "REAL    DEFAULT 0.0",
            "cm_after":    "REAL    DEFAULT 0.0",
            "asc_before":  "REAL    DEFAULT 0.0",
            "asc_after":   "REAL    DEFAULT 0.0",
            "dispatch_no": "INTEGER DEFAULT 0",
        }.items():
            if col not in existing_da:
                self.cursor.execute(
                    f"ALTER TABLE docket_articles ADD COLUMN {col} {defn}")

        # ── operators table (login / user management) ──────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS operators (
                operator_id   INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT    NOT NULL,
                pin_hash      TEXT    NOT NULL,
                role          TEXT    DEFAULT 'operator',
                is_active     INTEGER DEFAULT 1,
                created_at    TEXT    DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur = self.conn.execute("SELECT COUNT(*) FROM operators")
        if cur.fetchone()[0] == 0:
            import hashlib
            default_hash = hashlib.sha256("1234".encode()).hexdigest()
            self.cursor.execute(
                "INSERT INTO operators (name, pin_hash, role) VALUES (?,?,?)",
                ("Admin", default_hash, "admin")
            )

        # ── settings table ────────────────────────────────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key        TEXT PRIMARY KEY,
                value      TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )""")
        self.conn.commit()

        existing_keys = {r[0] for r in self.conn.execute("SELECT key FROM settings").fetchall()}
        default_settings = {
            'next_docket_no':       '1',
            'docket_no_prefix':     '',
            'docket_no_padding':    '0',
            'licensee_name':        'SHREE SWAMI MANAGEMENT SERVICES',
            'licence_id':           'MH2800324',
            'gst_number':           '27ACPFS8951D1ZL',
            'to_line':              'S.S.M. VASHI-400703',
            'annexure_b_title':     'ANNEXURE-B',
            'annexure_b_subtitle':  '(To accompany each consignment of franking of postal article tenders for dispatch)',
            'cert_rule_text':       'Certificate under rule 6(b)Of condition for using franking Machine .',
            'cert_body_text':       'We hereby Certify that the party mentioned heretioned hereunder is our genuine client and that the franking of articles done by us is bundle transaction of our side client.',
            'annexure_c_dept':      'DEPARTMENT OF POSTS',
            'annexure_c_subtitle':  'FRANKING MACHINE DAILY DOCKETS',
            'annexure_c_certify':   'I certify that at the close of Business today, mater reading of the machine relating to the window ticket mentioned is as show below:',
            'margin_top':    '10',
            'margin_bottom': '10',
            'margin_left':   '12',
            'margin_right':  '12',
            'font_title':    '10',
            'font_normal':   '8',
            'font_small':    '7',
            'font_table':    '7',
            'col_frank':    '16',
            'col_weight':   '19',
            'col_noart':    '15',
            'col_netval':   '18',
            'col_netpost':  '20',
            'col_sgst':     '15',
            'col_cgst':     '15',
            'col_gstround': '18',
            'col_totgst':   '18',
            'col_totval':   '19',
            'col_mailtype': '27',
            'show_sgst':    '1',
            'show_cgst':    '1',
            'show_gstround':'1',
        }
        for k, v in default_settings.items():
            if k not in existing_keys:
                self.conn.execute("INSERT INTO settings (key,value) VALUES (?,?)", (k, v))
        self.conn.commit()

    # ── Seed default rates (only if table is empty) ───────────────────────────
    def _seed_rates(self):
        count = self.cursor.execute(
            "SELECT COUNT(*) FROM postal_rates").fetchone()[0]
        if count > 0:
            return   # already seeded

        default_rates = [
            # (article_type, rate, weight_from, weight_to, gst_applicable, gst_included, description)
            ("INLAND LETTER",     2.50,  0,    20,  0, 0, "No GST applicable"),
            ("ORDINARY POST(5.9g)",5.90, 0,    50,  1, 1, "GST included in rate"),
            ("ORDINARY POST",     6.00,  0,    50,  1, 1, "GST included in rate"),
            ("ORDINARY POST(100g)",29.50,51,  100,  1, 1, "GST included in rate"),
            ("SPEED POST (50g)",  22.42, 0,    50,  1, 1, "GST included in rate"),
            ("SPEED POST (200g)", 34.22, 51,  200,  1, 1, "GST included in rate"),
            ("SPEED POST (500g)", 55.46, 201, 500,  1, 1, "GST included in rate"),
            ("SPEED POST (1kg)",  67.26, 501, 1000, 1, 1, "GST included in rate"),
        ]
        for r in default_rates:
            self.cursor.execute(
                """INSERT INTO postal_rates
                   (article_type, rate, weight_from, weight_to,
                    gst_applicable, gst_included, description)
                   VALUES (?,?,?,?,?,?,?)""", r)
        self.conn.commit()

    # ── Generic helpers ───────────────────────────────────────────────────────
    def execute_query(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def execute_update(self, query: str, params: tuple = ()) -> int:
        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor.rowcount

    def insert(self, query: str, params: tuple = ()) -> int:
        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor.lastrowid

    def begin_transaction(self):
        self.cursor.execute("BEGIN TRANSACTION")

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        if self.conn:
            self.conn.close()

    # ── Business helpers ──────────────────────────────────────────────────────
    def get_daily_docket_count(self, date_str: str = None) -> int:
        if date_str is None:
            date_str = datetime.now().strftime('%Y-%m-%d')
        result = self.execute_query(
            "SELECT COUNT(*) as count FROM dockets WHERE docket_date=?",
            (date_str,))
        return result[0]['count'] if result else 0

    def get_next_docket_number(self, machine_id: int, date: str = None) -> str:
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        machine = self.execute_query(
            "SELECT machine_code FROM franking_machines WHERE machine_id=?",
            (machine_id,))
        if not machine:
            raise ValueError(f"Machine ID {machine_id} not found")
        code     = machine[0]['machine_code']
        date_str = date.replace('-', '')
        count    = self.execute_query(
            "SELECT COUNT(*) as cnt FROM dockets "
            "WHERE machine_id=? AND docket_date=?",
            (machine_id, date))[0]['cnt']
        return f"{code}-{date_str}-{count + 1:03d}"

    # ── Context manager ───────────────────────────────────────────────────────
    def __enter__(self): return self
    def __exit__(self, *_): self.close()

class SettingsManager:
    """Simple key-value settings store backed by the settings table."""

    def __init__(self, db):
        self.db = db

    def get(self, key: str, default: str = '') -> str:
        rows = self.db.execute_query("SELECT value FROM settings WHERE key=?", (key,))
        return rows[0]['value'] if rows else default

    def get_int(self, key: str, default: int = 0) -> int:
        try: return int(self.get(key, str(default)))
        except ValueError: return default

    def get_float(self, key: str, default: float = 0.0) -> float:
        try: return float(self.get(key, str(default)))
        except ValueError: return default

    def set(self, key: str, value: str):
        self.db.execute_update(
            """INSERT INTO settings (key,value,updated_at)
               VALUES (?,?,CURRENT_TIMESTAMP)
               ON CONFLICT(key) DO UPDATE SET value=excluded.value,
               updated_at=CURRENT_TIMESTAMP""",
            (key, str(value)))

    def set_many(self, pairs: dict):
        for k, v in pairs.items():
            self.set(k, v)

    def next_docket_number(self) -> str:
        """Return next formatted docket number and increment counter."""
        num     = self.get_int('next_docket_no', 1)
        prefix  = self.get('docket_no_prefix', '')
        padding = self.get_int('docket_no_padding', 0)
        if padding > 0:
            num_str = str(num).zfill(padding)
        else:
            num_str = str(num)
        # Increment
        self.set('next_docket_no', str(num + 1))
        return f"{prefix}{num_str}"

    def get_all(self) -> dict:
        rows = self.db.execute_query("SELECT key, value FROM settings ORDER BY key")
        return {r['key']: r['value'] for r in rows}
