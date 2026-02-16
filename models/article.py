"""
Article data model — includes per-row running meter tracking:
  cm_before, cm_after, asc_before, asc_after, dispatch_no
"""
from typing import Optional, List


class Article:
    def __init__(
        self,
        article_id:      Optional[int] = None,
        docket_id:       Optional[int] = None,
        article_type:    str   = "",
        article_rate:    float = 0.0,
        article_count:   int   = 0,
        weight_grams:    int   = 0,
        net_value:       float = 0.0,
        net_postage:     float = 0.0,
        gst_applicable:  bool  = False,
        gst_percentage:  float = 0.0,
        taxable_value:   float = 0.0,
        cgst:            float = 0.0,
        sgst:            float = 0.0,
        gst_round_off:   float = 0.0,
        total_gst:       float = 0.0,
        total_value:     float = 0.0,
        # ── Per-row running meter values ──────────────────────────────────────
        cm_before:       float = 0.0,   # credit meter before this dispatch row
        cm_after:        float = 0.0,   # credit meter after  this dispatch row
        asc_before:      float = 0.0,   # ascending meter before
        asc_after:       float = 0.0,   # ascending meter after
        dispatch_no:     int   = 0,     # cumulative dispatch serial number
    ):
        self.article_id     = article_id
        self.docket_id      = docket_id
        self.article_type   = article_type
        self.article_rate   = article_rate
        self.article_count  = article_count
        self.weight_grams   = weight_grams
        self.net_value      = net_value
        self.net_postage    = net_postage
        self.gst_applicable = gst_applicable
        self.gst_percentage = gst_percentage
        self.taxable_value  = taxable_value
        self.cgst           = cgst
        self.sgst           = sgst
        self.gst_round_off  = gst_round_off
        self.total_gst      = total_gst
        self.total_value    = total_value
        self.cm_before      = cm_before
        self.cm_after       = cm_after
        self.asc_before     = asc_before
        self.asc_after      = asc_after
        self.dispatch_no    = dispatch_no

    @classmethod
    def from_db_row(cls, row):
        if row is None:
            return None
        keys = row.keys()
        return cls(
            article_id=row['article_id'],
            docket_id=row['docket_id'],
            article_type=row['article_type'],
            article_rate=row['article_rate'],
            article_count=row['article_count'],
            weight_grams=row['weight_grams'],
            net_value=row['net_value'],
            net_postage=row['net_postage'],
            gst_applicable=bool(row['gst_applicable']),
            gst_percentage=row['gst_percentage'],
            taxable_value=row['taxable_value'],
            cgst=row['cgst'],
            sgst=row['sgst'],
            gst_round_off=row['gst_round_off'],
            total_gst=row['total_gst'],
            total_value=row['total_value'],
            cm_before=row['cm_before']    if 'cm_before'   in keys else 0.0,
            cm_after=row['cm_after']      if 'cm_after'    in keys else 0.0,
            asc_before=row['asc_before']  if 'asc_before'  in keys else 0.0,
            asc_after=row['asc_after']    if 'asc_after'   in keys else 0.0,
            dispatch_no=row['dispatch_no'] if 'dispatch_no' in keys else 0,
        )

    def validate(self) -> tuple[bool, str]:
        if not self.article_type.strip(): return False, "Article type is required"
        if self.article_rate <= 0:        return False, "Article rate must be > 0"
        if self.article_count <= 0:       return False, "Article count must be > 0"
        if self.weight_grams < 0:         return False, "Weight cannot be negative"
        return True, ""

    def __str__(self):
        return f"{self.article_type} – ₹{self.article_rate} × {self.article_count}"

    def __repr__(self):
        return f"Article(id={self.article_id}, type='{self.article_type}')"


class ArticleRepository:
    def __init__(self, db):
        self.db = db

    def create(self, article: Article) -> int:
        ok, err = article.validate()
        if not ok: raise ValueError(err)
        aid = self.db.insert(
            """INSERT INTO docket_articles (
                   docket_id, article_type, article_rate, article_count,
                   weight_grams, net_value, net_postage, gst_applicable,
                   gst_percentage, taxable_value, cgst, sgst, gst_round_off,
                   total_gst, total_value,
                   cm_before, cm_after, asc_before, asc_after, dispatch_no
               ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (article.docket_id, article.article_type, article.article_rate,
             article.article_count, article.weight_grams,
             article.net_value, article.net_postage,
             int(article.gst_applicable), article.gst_percentage,
             article.taxable_value, article.cgst, article.sgst,
             article.gst_round_off, article.total_gst, article.total_value,
             article.cm_before,  article.cm_after,
             article.asc_before, article.asc_after, article.dispatch_no)
        )
        article.article_id = aid
        return aid

    def create_batch(self, articles: List[Article]) -> List[int]:
        return [self.create(a) for a in articles]

    def get_by_docket(self, docket_id: int) -> List[Article]:
        rows = self.db.execute_query(
            "SELECT * FROM docket_articles WHERE docket_id=? ORDER BY article_id",
            (docket_id,))
        return [Article.from_db_row(r) for r in rows]

    def get_by_id(self, article_id: int) -> Optional[Article]:
        rows = self.db.execute_query(
            "SELECT * FROM docket_articles WHERE article_id=?", (article_id,))
        return Article.from_db_row(rows[0]) if rows else None

    def update(self, article: Article) -> bool:
        ok, err = article.validate()
        if not ok: raise ValueError(err)
        rows = self.db.execute_update(
            """UPDATE docket_articles SET
                   article_type=?, article_rate=?, article_count=?,
                   weight_grams=?, net_value=?, net_postage=?,
                   gst_applicable=?, gst_percentage=?, taxable_value=?,
                   cgst=?, sgst=?, gst_round_off=?, total_gst=?, total_value=?,
                   cm_before=?, cm_after=?, asc_before=?, asc_after=?, dispatch_no=?
               WHERE article_id=?""",
            (article.article_type, article.article_rate, article.article_count,
             article.weight_grams, article.net_value, article.net_postage,
             int(article.gst_applicable), article.gst_percentage,
             article.taxable_value, article.cgst, article.sgst,
             article.gst_round_off, article.total_gst, article.total_value,
             article.cm_before,  article.cm_after,
             article.asc_before, article.asc_after, article.dispatch_no,
             article.article_id)
        )
        return rows > 0

    def delete(self, article_id: int) -> bool:
        rows = self.db.execute_update(
            "DELETE FROM docket_articles WHERE article_id=?", (article_id,))
        return rows > 0

    def delete_by_docket(self, docket_id: int) -> bool:
        rows = self.db.execute_update(
            "DELETE FROM docket_articles WHERE docket_id=?", (docket_id,))
        return rows > 0
