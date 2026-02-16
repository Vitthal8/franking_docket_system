"""
Franking Machine data model
All 10 fields + ascending_meter + dispatch_count for running meter tracking
"""
from typing import Optional, List
from datetime import datetime


class FrankingMachine:
    def __init__(
        self,
        machine_id:              Optional[int]      = None,
        machine_code:            str                = "",
        machine_name:            str                = "",
        location:                str                = "",
        gst_number:              str                = "",
        licensee_name:           str                = "",
        license_id:              str                = "",
        window_ticket_count:     int                = 0,
        last_docket_store:       str                = "",
        credit_meter_before:     float              = 0.0,
        credit_meter_after:      float              = 0.0,
        credit_before_franking:  float              = 0.0,
        credit_after_franking:   float              = 0.0,
        ascending_meter:         float              = 0.0,
        dispatch_count:          int                = 0,
        is_active:               bool               = True,
        created_at:              Optional[datetime] = None,
        updated_at:              Optional[datetime] = None,
    ):
        self.machine_id             = machine_id
        self.machine_code           = machine_code
        self.machine_name           = machine_name
        self.location               = location
        self.gst_number             = gst_number
        self.licensee_name          = licensee_name
        self.license_id             = license_id
        self.window_ticket_count    = window_ticket_count
        self.last_docket_store      = last_docket_store
        self.credit_meter_before    = credit_meter_before
        self.credit_meter_after     = credit_meter_after
        self.credit_before_franking = credit_before_franking
        self.credit_after_franking  = credit_after_franking
        self.ascending_meter        = ascending_meter
        self.dispatch_count         = dispatch_count
        self.is_active              = is_active
        self.created_at             = created_at or datetime.now()
        self.updated_at             = updated_at or datetime.now()

    @classmethod
    def from_db_row(cls, row):
        if row is None:
            return None
        keys = row.keys()
        return cls(
            machine_id=row['machine_id'],
            machine_code=row['machine_code'],
            machine_name=row['machine_name'],
            location=row['location'] or "",
            gst_number=row['gst_number'] if 'gst_number' in row.keys() else "",
            licensee_name=row['licensee_name'],
            license_id=row['license_id'],
            window_ticket_count=row['window_ticket_count'] or 0,
            last_docket_store=row['last_docket_store'] or "",
            credit_meter_before=row['credit_meter_before'] or 0.0,
            credit_meter_after=row['credit_meter_after'] or 0.0,
            credit_before_franking=row['credit_before_franking'] or 0.0,
            credit_after_franking=row['credit_after_franking'] or 0.0,
            ascending_meter=row['ascending_meter'] if 'ascending_meter' in keys else 0.0,
            dispatch_count=row['dispatch_count'] if 'dispatch_count' in keys else 0,
            is_active=bool(row['is_active']),
            created_at=row['created_at'],
            updated_at=row['updated_at'],
        )

    def validate(self) -> tuple[bool, str]:
        if not self.machine_code.strip():  return False, "Machine Code is required"
        if not self.machine_name.strip():  return False, "Machine Name is required"
        if not self.licensee_name.strip(): return False, "Name of Licensee is required"
        if not self.license_id.strip():    return False, "Licence ID is required"
        return True, ""

    def __str__(self):  return f"{self.machine_code} – {self.machine_name}"
    def __repr__(self): return f"FrankingMachine(id={self.machine_id}, code='{self.machine_code}')"


class FrankingMachineRepository:
    def __init__(self, db):
        self.db = db

    def create(self, m: FrankingMachine) -> int:
        ok, err = m.validate()
        if not ok: raise ValueError(err)
        try:
            mid = self.db.insert(
                """INSERT INTO franking_machines (
                       machine_code, machine_name, location,
                       licensee_name, license_id, gst_number,
                       window_ticket_count, last_docket_store,
                       credit_meter_before, credit_meter_after,
                       credit_before_franking, credit_after_franking,
                       ascending_meter, dispatch_count, is_active
                   ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (m.machine_code, m.machine_name, m.location,
                 m.licensee_name, m.license_id, getattr(m,'gst_number',''),
                 m.window_ticket_count, m.last_docket_store,
                 m.credit_meter_before, m.credit_meter_after,
                 m.credit_before_franking, m.credit_after_franking,
                 m.ascending_meter, m.dispatch_count, int(m.is_active))
            )
            m.machine_id = mid
            return mid
        except Exception as e:
            if "UNIQUE constraint failed" in str(e):
                raise ValueError(f"Machine code '{m.machine_code}' already exists")
            raise

    def update(self, m: FrankingMachine) -> bool:
        ok, err = m.validate()
        if not ok: raise ValueError(err)
        rows = self.db.execute_update(
            """UPDATE franking_machines SET
                   machine_code=?, machine_name=?, location=?,
                   licensee_name=?, license_id=?, gst_number=?,
                   window_ticket_count=?, last_docket_store=?,
                   credit_meter_before=?, credit_meter_after=?,
                   credit_before_franking=?, credit_after_franking=?,
                   ascending_meter=?, dispatch_count=?,
                   is_active=?, updated_at=CURRENT_TIMESTAMP
               WHERE machine_id=?""",
            (m.machine_code, m.machine_name, m.location,
             m.licensee_name, m.license_id, getattr(m,'gst_number',''),
             m.window_ticket_count, m.last_docket_store,
             m.credit_meter_before, m.credit_meter_after,
             m.credit_before_franking, m.credit_after_franking,
             m.ascending_meter, m.dispatch_count,
             int(m.is_active), m.machine_id)
        )
        return rows > 0

    def update_after_docket(
        self, machine_id: int,
        credit_before: float, credit_after: float,
        ascending_meter: float, dispatch_count: int,
        docket_number: str
    ) -> bool:
        """
        Called after every docket is saved.

        credit_before   = docket's opening credit (stored for reference / PDF)
        credit_after    = final running balance after last row
                          ← THIS becomes credit_before_franking for the NEXT docket
        ascending_meter = ascending meter value after last row
        dispatch_count  = dispatch serial number after last row
        """
        rows = self.db.execute_update(
            """UPDATE franking_machines SET
                   credit_meter_before=?,
                   credit_meter_after=?,
                   credit_before_franking=?,
                   credit_after_franking=?,
                   ascending_meter=?,
                   dispatch_count=?,
                   last_docket_store=?,
                   updated_at=CURRENT_TIMESTAMP
               WHERE machine_id=?""",
            (
                credit_before,   # CM before this whole docket (col 29 first row)
                credit_after,    # CM after  this whole docket (col 31 last row)
                credit_after,    # ← NEW credit_before for NEXT docket auto-fill
                credit_after,    # credit_after_franking (same)
                ascending_meter, dispatch_count,
                docket_number, machine_id
            )
        )
        return rows > 0

    def update_credit_fields(self, machine_id, credit_meter_before,
                              credit_meter_after, credit_before_franking,
                              credit_after_franking) -> bool:
        rows = self.db.execute_update(
            """UPDATE franking_machines SET
                   credit_meter_before=?, credit_meter_after=?,
                   credit_before_franking=?, credit_after_franking=?,
                   updated_at=CURRENT_TIMESTAMP
               WHERE machine_id=?""",
            (credit_meter_before, credit_meter_after,
             credit_before_franking, credit_after_franking, machine_id))
        return rows > 0

    def update_last_docket_store(self, machine_id: int, docket_number: str) -> bool:
        rows = self.db.execute_update(
            "UPDATE franking_machines SET last_docket_store=?, "
            "updated_at=CURRENT_TIMESTAMP WHERE machine_id=?",
            (docket_number, machine_id))
        return rows > 0

    def get_by_id(self, machine_id: int):
        rows = self.db.execute_query(
            "SELECT * FROM franking_machines WHERE machine_id=?", (machine_id,))
        return FrankingMachine.from_db_row(rows[0]) if rows else None

    def get_by_code(self, code: str):
        rows = self.db.execute_query(
            "SELECT * FROM franking_machines WHERE machine_code=?", (code,))
        return FrankingMachine.from_db_row(rows[0]) if rows else None

    def get_all(self, active_only: bool = True):
        if active_only:
            rows = self.db.execute_query(
                "SELECT * FROM franking_machines WHERE is_active=1 ORDER BY machine_code")
        else:
            rows = self.db.execute_query(
                "SELECT * FROM franking_machines ORDER BY machine_code")
        return [FrankingMachine.from_db_row(r) for r in rows]

    def delete(self, machine_id: int, soft: bool = True) -> bool:
        if soft:
            rows = self.db.execute_update(
                "UPDATE franking_machines SET is_active=0 WHERE machine_id=?",
                (machine_id,))
        else:
            rows = self.db.execute_update(
                "DELETE FROM franking_machines WHERE machine_id=?",
                (machine_id,))
        return rows > 0
