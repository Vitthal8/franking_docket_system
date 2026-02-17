"""
PDF Generator — India Post Franking Docket
Generates ANNEXURE-B + ANNEXURE-C on a single A4 portrait page,
exactly matching the user's existing printed format.
"""

import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable,
)

from models.docket import Docket


def _p(text, style):
    return Paragraph(str(text) if text is not None else "", style)


class PDFGenerator:
    """Generates India Post ANNEXURE-B + ANNEXURE-C docket PDF."""

    def __init__(self, output_dir: str = "reports", settings: dict = None):
        self.output_dir = output_dir
        self.cfg = settings or {}   # populated from SettingsManager.get_all()
        os.makedirs(output_dir, exist_ok=True)
        self._init_styles()

    def _c(self, key: str, default):
        """Get a config value, casting to float for numeric keys."""
        val = self.cfg.get(key)
        if val is None:
            return default
        try:
            return type(default)(val)
        except (ValueError, TypeError):
            return default

    def _init_styles(self):
        fn  = self._c('font_normal', 8.0)
        fs  = self._c('font_small',  7.0)
        ft  = self._c('font_title',  10.0)
        self.s_normal  = ParagraphStyle("normal",  fontName="Helvetica",      fontSize=fn, leading=fn+3)
        self.s_bold    = ParagraphStyle("bold",    fontName="Helvetica-Bold", fontSize=fn, leading=fn+3)
        self.s_small   = ParagraphStyle("small",   fontName="Helvetica",      fontSize=fs, leading=fs+2)
        self.s_small_b = ParagraphStyle("smallb",  fontName="Helvetica-Bold", fontSize=fs, leading=fs+2)
        self.s_title   = ParagraphStyle("title",   fontName="Helvetica-Bold", fontSize=ft, leading=ft+3, alignment=TA_CENTER)
        self.s_center  = ParagraphStyle("center",  fontName="Helvetica",      fontSize=fn, leading=fn+3, alignment=TA_CENTER)
        self.s_center_b= ParagraphStyle("centerb", fontName="Helvetica-Bold", fontSize=fn, leading=fn+3, alignment=TA_CENTER)
        self.s_right   = ParagraphStyle("right",   fontName="Helvetica",      fontSize=fn, leading=fn+3, alignment=TA_RIGHT)
        self.s_right_b = ParagraphStyle("rightb",  fontName="Helvetica-Bold", fontSize=fn, leading=fn+3, alignment=TA_RIGHT)

    # ── Main entry ─────────────────────────────────────────────────────────────
    def generate_docket_pdf(self, docket: Docket) -> str:
        filename = f"Docket_{docket.docket_number}.pdf"
        filepath = os.path.join(self.output_dir, filename)

        doc = SimpleDocTemplate(
            filepath, pagesize=A4,
            rightMargin=self._c('margin_right',  12) * mm,
            leftMargin= self._c('margin_left',   12) * mm,
            topMargin=  self._c('margin_top',    10) * mm,
            bottomMargin=self._c('margin_bottom',10) * mm,
        )

        story  = self._annexure_b(docket)
        story += [Spacer(1, 4*mm),
                  HRFlowable(width="100%", thickness=1, color=colors.black),
                  Spacer(1, 3*mm)]
        story += self._annexure_c(docket)

        doc.build(story)
        return filepath

    # ── ANNEXURE-B ─────────────────────────────────────────────────────────────
    def _annexure_b(self, docket: Docket) -> list:
        m  = docket.machine
        c  = docket.customer

        licensee    = m.licensee_name        if m else "SHREE SWAMI MANAGEMENT SERVICES"
        licence_id  = m.license_id           if m else "MH2800324"
        ticket_no   = m.machine_code         if m else ""
        gst_no      = getattr(m, 'gst_number', '27ACPFS8951D1ZL') if m else "27ACPFS8951D1ZL"
        post_office = getattr(m, 'location',   'S.S.M. VASHI-400703')  if m else "S.S.M. VASHI-400703"

        cust_name   = c.customer_name    if c else ""
        cust_addr   = c.customer_address if c else ""
        cust_email  = getattr(c, 'email', '') or '' if c else ""

        date_str    = docket.docket_date.strftime('%d.%m.%Y') \
                      if hasattr(docket.docket_date, 'strftime') else str(docket.docket_date)

        # Despatch display number: last segment of docket_number, no leading zeros
        dispatch_display = docket.docket_number.split('-')[-1].lstrip('0') or '1'

        arts       = docket.articles or []
        total_art  = sum(a.article_count for a in arts)
        total_val  = sum(a.total_value   for a in arts)

        story = []

        # Title
        story.append(_p("ANNEXURE-B", self.s_title))
        story.append(_p(
            "(To accompany each consignment of franking of postal article tenders for dispatch)",
            ParagraphStyle("sub", fontName="Helvetica", fontSize=7, leading=9, alignment=TA_CENTER)))
        story.append(Spacer(1, 2*mm))

        # Despatch no + date
        story.append(Table([[
            _p(f"Dispatch No.   <b>{dispatch_display}</b>", self.s_bold),
            _p(f"DATE : <b>{date_str}</b>", self.s_right_b),
        ]], colWidths=["70%","30%"],
        style=[("VALIGN",(0,0),(-1,-1),"MIDDLE")]))

        story.append(Spacer(1,1*mm))
        story.append(_p(f"Name of Licencee : <b>{licensee}</b>", self.s_bold))
        story.append(_p(f"   Licence ID             : <b>{licence_id}</b>", self.s_normal))
        story.append(_p(f"   No. of windowTicket:<b>{ticket_no}</b>", self.s_normal))
        story.append(_p(f"GST NO:-<b>{gst_no}</b>", self.s_normal))
        story.append(Spacer(1,1*mm))
        story.append(_p(
            "Machine franked Articled of the following frank value are tendered are separate bundles as show against each below:",
            self.s_normal))
        story.append(Spacer(1,1*mm))

        # Date stamp / Signature header
        # story.append(Table([[
        #     _p("Date Stamp of Office of posting:", self.s_normal),
        #     _p("(Signature of Licencee)", self.s_right),
        # ]], colWidths=["60%","40%"],
        # style=[("VALIGN",(0,0),(-1,-1),"BOTTOM"),("BOTTOMPADDING",(0,0),(-1,-1),10)]))

        # Article table
        story += self._article_table(arts)

        # Total row — same column widths
        cw = self._col_widths()
        total_row = [["TOTAL","",str(total_art),"","","","","","",f"{total_val:.2f}",""]]
        tt = Table(total_row, colWidths=cw, style=[
            ("FONTNAME",    (0,0),(-1,-1),"Helvetica-Bold"),
            ("FONTSIZE",    (0,0),(-1,-1),8),
            ("GRID",        (0,0),(-1,-1),0.4,colors.black),
            ("BACKGROUND",  (0,0),(-1,-1),colors.HexColor("#f0f0f0")),
            ("ALIGN",       (0,0),(-1,-1),"CENTER"),
            ("TOPPADDING",  (0,0),(-1,-1),2),
            ("BOTTOMPADDING",(0,0),(-1,-1),2),
        ])
        story.append(tt)
        story.append(Spacer(1,2*mm))

        # To / Certificate
        to_line = self.cfg.get("to_line", "") or post_office
        story.append(_p("To,", self.s_normal))
        story.append(_p(f"The {to_line}", self.s_bold))
        story.append(Spacer(1,2*mm))
        story.append(_p(self.cfg.get("cert_rule_text",
            "Certificate under rule 6(b)Of condition for using franking Machine ."), self.s_bold))
        story.append(_p(f"   Licence ID             : {licence_id}", self.s_normal))
        story.append(_p(self.cfg.get("cert_body_text",
            "We hereby Certify that the party mentioned heretioned hereunder is our genuine client "
            "and that the franking of articles done by us is bundle transaction of our side client."), self.s_small))
        story.append(Spacer(1,1*mm))

        # Per-article frank value for certificate
        frank_val_display = f"{arts[0].article_rate:.2f}" if arts else "0.00"

        cert = Table([
            [_p("Name of the client:    ", self.s_bold),  _p(cust_name,  self.s_normal)],
            [_p("Complete Address:",       self.s_bold),  _p(cust_addr,  self.s_small)],
            [_p("Authorised email ID:",    self.s_bold),  _p(cust_email, self.s_normal)],
            [_p("No. of articles:             ", self.s_bold), _p(str(total_art), self.s_normal)],
            [_p("Value of postage:            ", self.s_bold), _p(frank_val_display, self.s_normal)],
            [_p("Total value :      ",     self.s_bold),  _p(f"{total_val:.2f}", self.s_normal)],
        ], colWidths=[4.5*cm, None])
        cert.setStyle(TableStyle([
            ("VALIGN",       (0,0),(-1,-1),"TOP"),
            ("TOPPADDING",   (0,0),(-1,-1),2),
            ("BOTTOMPADDING",(0,0),(-1,-1),2),
        ]))
        story.append(cert)
        story.append(Spacer(1,2*mm))
        # story.append(_p(cust_addr, ParagraphStyle("ar", fontName="Helvetica",
        #                                            fontSize=7, leading=9, alignment=TA_RIGHT)))
        return story

    @staticmethod
    def _col_widths():
        # Frank Value | Weight | No of Art | Net Value | Net Postage |
        # SGST | CGST | GST Round Off | Total GST | Total Value | Type of Mail
        return [1.6*cm, 1.9*cm, 1.5*cm, 1.8*cm, 2.0*cm,
                1.5*cm, 1.5*cm, 1.8*cm, 1.8*cm, 1.9*cm, 2.7*cm]

    def _article_table(self, arts: list) -> list:
        sc = ParagraphStyle("sc", fontName="Helvetica-Bold",
                            fontSize=7, leading=8, alignment=TA_CENTER)
        sr = ParagraphStyle("sr", fontName="Helvetica",
                            fontSize=7, leading=9, alignment=TA_RIGHT)
        sc2= ParagraphStyle("sc2",fontName="Helvetica",
                            fontSize=7, leading=9, alignment=TA_CENTER)

        hdr1 = [_p("FRANK",sc), _p("WEIGHT OF",sc), _p("NO OF ",sc),
                _p("NET ",sc),  _p("NET ",sc),        _p("GST",sc),
                "",              _p("GST ROUND",sc),  _p("TOTAL ",sc),
                _p("TOTAL ",sc),_p("TYPE OF ",sc)]
        hdr2 = [_p("Value",sc), _p("ARTICLE",sc),  _p("ARTICLE",sc),
                _p("VALUE",sc), _p("POSTAGE",sc),   _p("SGST",sc),
                _p("CGST",sc),  _p("OFF",sc),       _p("GST",sc),
                _p("VALUE",sc), _p("MAIL",sc)]

        data = [hdr1, hdr2]
        for a in arts:
            gst    = a.gst_applicable
            wt_str = f"{a.weight_grams:02d}GRAM" if a.weight_grams else ""
            data.append([
                _p(f"{a.article_rate:.2f}",            sr),
                _p(wt_str,                             sc2),
                _p(str(a.article_count),               sc2),
                _p(f"{a.net_value:.2f}",               sr),
                _p(f"{a.net_postage:.2f}",             sr),  # NET POSTAGE = count × net_value (ex-GST)
                _p(f"{a.sgst:.2f}" if gst else "0.00", sr),
                _p(f"{a.cgst:.2f}" if gst else "0.00", sr),
                _p(f"{a.gst_round_off:.2f}",           sr),
                _p(f"{a.total_gst:.2f}",               sr),
                _p(f"{a.total_value:.2f}",             sr),
                _p(a.article_type,                     sc2),
            ])

        tbl = Table(data, colWidths=self._col_widths(), repeatRows=2)
        tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,1), colors.HexColor("#d0d0d0")),
            ("FONTNAME",     (0,0),(-1,1), "Helvetica-Bold"),
            ("ALIGN",        (0,0),(-1,1), "CENTER"),
            ("VALIGN",       (0,0),(-1,-1),"MIDDLE"),
            ("FONTSIZE",     (0,2),(-1,-1),8),
            ("GRID",         (0,0),(-1,-1),0.4,colors.black),
            ("ROWBACKGROUNDS",(0,2),(-1,-1),[colors.white, colors.HexColor("#f9f9f9")]),
            ("TOPPADDING",   (0,0),(-1,-1),2),
            ("BOTTOMPADDING",(0,0),(-1,-1),2),
        ]))
        return [tbl]

    # ── ANNEXURE-C ─────────────────────────────────────────────────────────────
    def _annexure_c(self, docket: Docket) -> list:
        m = docket.machine
        licensee   = m.licensee_name if m else "SHREE SWAMI MANAGEMENT SERVICES"
        licence_id = m.license_id    if m else "MH2800324"
        location   = getattr(m, 'location', '') if m else ''

        arts       = docket.articles or []
        cm_before  = arts[0].cm_before   if arts else docket.credit_before
        asc_before = arts[0].asc_before  if arts else 0.0
        cm_after   = arts[-1].cm_after   if arts else docket.credit_after
        asc_after  = arts[-1].asc_after  if arts else 0.0
        # "No. of dispatches made during the day" = daily sequence number
        # i.e. last segment of docket_number (P851063-20260214-001 → 1)
        try:
            dispatch_no = int(docket.docket_number.split('-')[-1])
        except (ValueError, IndexError):
            dispatch_no = arts[-1].dispatch_no if arts else 1
        total_val  = sum(a.total_value for a in arts)

        date_str   = docket.docket_date.strftime('%d.%m.%Y') \
                     if hasattr(docket.docket_date, 'strftime') else str(docket.docket_date)

        full_addr  = f"{licensee}, {location}".strip(", ")

        story = []
        story.append(_p("ANNEXURE-C", self.s_title))
        story.append(_p(self.cfg.get("annexure_c_dept","DEPARTMENT OF POSTS"), self.s_title))
        story.append(_p(self.cfg.get("annexure_c_subtitle","FRANKING MACHINE DAILY DOCKETS"), self.s_title))
        story.append(Spacer(1,2*mm))

        story.append(_p(f"Name of license : {full_addr}", self.s_normal))
        story.append(_p(f" Licence ID : {licence_id}", self.s_normal))
        story.append(Spacer(1,1*mm))
        story.append(_p(self.cfg.get("annexure_c_certify",
            "I certify that at the close of Business today, mater reading of the machine "
            "relating to the window ticket mentioned is as show below:"), self.s_small))
        story.append(Spacer(1,2*mm))

        meter = Table([
            [_p("1. Credit meter before dispatch:",          self.s_bold), _p(f"{cm_before:.2f}",  self.s_normal)],
            [_p("2. Ascending meter before dispatch:",       self.s_bold), _p(f"{asc_before:.2f}", self.s_normal)],
            [_p("3. Credit meter after dispatch:",           self.s_bold), _p(f"{cm_after:.2f}",   self.s_normal)],
            [_p("4. Ascending meter after dispatch:",        self.s_bold), _p(f"{asc_after:.2f}",  self.s_normal)],
            [_p("5. No. of dispatches made during the day:", self.s_bold), _p(str(dispatch_no),    self.s_normal)],
            [_p("6. ", self.s_bold), _p(f"{total_val:.2f}", self.s_normal)],
        ], colWidths=[8*cm, None])
        meter.setStyle(TableStyle([
            ("VALIGN",       (0,0),(-1,-1),"MIDDLE"),
            ("TOPPADDING",   (0,0),(-1,-1),3),
            ("BOTTOMPADDING",(0,0),(-1,-1),3),
        ]))
        story.append(meter)
        story.append(Spacer(1,2*mm))

        story.append(Table([[
             _p(f"", self.s_bold),
            _p("(Signature of Licencee)", self.s_right),
        ]], colWidths=["50%","50%"],
        style=[("VALIGN",(0,0),(-1,-1),"BOTTOM"),("BOTTOMPADDING",(0,0),(-1,-1),16)]))

        story.append(Table([[
            "",
            _p("Date, stamp of the\noffices for posting",
               ParagraphStyle("ds", fontName="Helvetica", fontSize=7,
                              leading=9, alignment=TA_RIGHT)),
        ]], colWidths=["50%","50%"]))

        return story

    # ── Summary report ─────────────────────────────────────────────────────────
    def generate_summary_report(self, date_from, date_to, summary,
                                 machine_rows, customer_rows, daily_dockets) -> str:
        filename = f"Report_{date_from}_to_{date_to}.pdf"
        filepath = os.path.join(self.output_dir, filename)

        C_HDR  = colors.HexColor('#1a237e')
        C_ALT  = colors.HexColor('#f5f5f5')
        C_GRN  = colors.HexColor('#1b5e20')
        C_GREY = colors.grey

        doc = SimpleDocTemplate(filepath, pagesize=A4,
                                rightMargin=1.5*cm, leftMargin=1.5*cm,
                                topMargin=1.5*cm,  bottomMargin=1.5*cm)

        s_title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=12, leading=16, alignment=TA_CENTER)
        s_sub   = ParagraphStyle("s", fontName="Helvetica",      fontSize=9,  leading=12, alignment=TA_CENTER)
        s_sec   = ParagraphStyle("sec",fontName="Helvetica-Bold", fontSize=9,  leading=12, textColor=C_GRN, spaceAfter=2)

        def ts(hc=C_HDR):
            return TableStyle([
                ('BACKGROUND', (0,0),(-1,0), hc),
                ('TEXTCOLOR',  (0,0),(-1,0), colors.whitesmoke),
                ('FONTNAME',   (0,0),(-1,0), 'Helvetica-Bold'),
                ('FONTSIZE',   (0,0),(-1,-1), 8),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,C_ALT]),
                ('GRID',       (0,0),(-1,-1), 0.4, C_GREY),
                ('ALIGN',      (0,0),(-1,0), 'CENTER'),
                ('TOPPADDING', (0,0),(-1,-1), 3),
                ('BOTTOMPADDING',(0,0),(-1,-1), 3),
            ])

        story = [
            Paragraph("INDIA POST — FRANKING DOCKET SUMMARY REPORT", s_title),
            Paragraph(f"Period: {date_from}  to  {date_to}", s_sub),
            Spacer(1,4*mm),
        ]

        ov = Table([
            ["Total Dockets","Total Articles","Total Postage (₹)","Total GST (₹)","Grand Total (₹)"],
            [str(summary.get("total_dockets",0)), str(summary.get("total_articles",0)),
             f"{summary.get('total_postage',0):,.2f}", f"{summary.get('total_gst',0):,.2f}",
             f"{summary.get('grand_total',0):,.2f}"],
        ], colWidths=[3*cm,3*cm,3.5*cm,3.5*cm,3.5*cm])
        ov.setStyle(ts()); story += [ov, Spacer(1,4*mm)]

        if machine_rows:
            story.append(Paragraph("MACHINE-WISE BREAKDOWN", s_sec))
            rows = [["Machine","Name","Dockets","Articles","Postage (₹)","GST (₹)","Grand Total (₹)"]]
            for m in machine_rows:
                rows.append([m["machine_code"],m["machine_name"],
                              str(m["total_dockets"]),str(m["total_articles"]),
                              f"{m['total_postage']:,.2f}",f"{m['total_gst']:,.2f}",f"{m['grand_total']:,.2f}"])
            t = Table(rows, colWidths=[2.5*cm,3.5*cm,2*cm,2*cm,3*cm,2.5*cm,3*cm])
            t.setStyle(ts(C_GRN)); story += [t, Spacer(1,4*mm)]

        if customer_rows:
            story.append(Paragraph("CUSTOMER-WISE BREAKDOWN", s_sec))
            rows = [["Customer","Dockets","Articles","Postage (₹)","GST (₹)","Grand Total (₹)"]]
            for c in customer_rows:
                rows.append([c["customer_name"],str(c["total_dockets"]),str(c["total_articles"]),
                              f"{c['total_postage']:,.2f}",f"{c['total_gst']:,.2f}",f"{c['grand_total']:,.2f}"])
            t = Table(rows, colWidths=[5*cm,2*cm,2*cm,3*cm,2.5*cm,3*cm])
            t.setStyle(ts(colors.HexColor('#4a148c'))); story += [t, Spacer(1,4*mm)]

        if daily_dockets:
            story.append(Paragraph("DOCKET REGISTER", s_sec))
            rows = [["Docket No","Date","Customer","Machine","Articles","Postage","GST","Total","CM Before","CM After"]]
            for d in daily_dockets:
                rows.append([d.docket_number, d.docket_date.strftime('%d-%m-%Y'),
                              (d.customer.customer_name[:20] if d.customer else "—"),
                              (d.machine.machine_code if d.machine else "—"),
                              str(d.total_articles),
                              f"{d.total_postage:,.2f}", f"{d.total_gst:,.2f}", f"{d.grand_total:,.2f}",
                              f"{d.credit_before:,.2f}", f"{d.credit_after:,.2f}"])
            t = Table(rows, colWidths=[3.2*cm,2*cm,3*cm,1.8*cm,1.5*cm,2.2*cm,2*cm,2.2*cm,2.2*cm,2.2*cm], repeatRows=1)
            t.setStyle(ts()); story.append(t)

        gen_time = datetime.now().strftime('%d-%b-%Y %I:%M %p')
        story += [Spacer(1,4*mm),
                  Paragraph(f"<i>Generated: {gen_time}</i>",
                             ParagraphStyle("ft", fontName="Helvetica-Oblique", fontSize=7, leading=9))]
        doc.build(story)
        return filepath
