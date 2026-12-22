"""Build IIIT Raichur styled PDF and DOCX final reports with embedded figures."""

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from fpdf import FPDF

BASE = Path("reports/stage12")
FIG = BASE / "figures"
NAVY = (27, 54, 93)


class IIITReportPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.is_title_page = True

    def header(self):
        if self.is_title_page or self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(100, 116, 139)
        self.cell(self.epw / 2, 6, "Global News Intelligence & Event Discovery Platform", align="L")
        self.cell(self.epw / 2, 6, "IIIT Raichur", align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*NAVY)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def footer(self):
        if self.is_title_page or self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(100, 116, 139)
        self.cell(0, 10, f"{self.page_no()}", align="C")

    def chapter_title(self, label: str, title: str):
        self.add_page()
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*NAVY)
        self.cell(0, 7, label.upper(), new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "B", 18)
        self.multi_cell(self.epw, 9, title)
        self.set_draw_color(*NAVY)
        self.line(self.l_margin, self.get_y() + 1, self.w - self.r_margin, self.get_y() + 1)
        self.ln(6)
        self.set_text_color(15, 23, 42)

    def section_title(self, title: str):
        self.ln(3)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*NAVY)
        self.multi_cell(self.epw, 7, title)
        self.ln(1)
        self.set_text_color(15, 23, 42)

    def body_text(self, text: str):
        self.set_font("Helvetica", "", 10.5)
        self.set_text_color(15, 23, 42)
        self.set_x(self.l_margin)
        self.multi_cell(self.epw, 5.8, text.encode("latin-1", "replace").decode("latin-1"))
        self.ln(2)

    def add_figure(self, img_path: Path, caption: str, width_mm: float = 165):
        if not img_path.exists():
            return
        if self.get_y() > 195:
            self.add_page()
        x = (self.w - width_mm) / 2
        self.image(str(img_path), x=x, w=width_mm)
        self.ln(2)
        self.set_font("Helvetica", "I", 9.5)
        self.set_text_color(71, 85, 105)
        self.set_x(self.l_margin)
        self.multi_cell(self.epw, 5, caption.encode("latin-1", "replace").decode("latin-1"), align="C")
        self.ln(4)
        self.set_text_color(15, 23, 42)

    def add_table(self, headers: list[str], rows: list[list[str]]):
        col_w = self.epw / len(headers)
        self.set_font("Helvetica", "B", 9.5)
        self.set_fill_color(*NAVY)
        self.set_text_color(255, 255, 255)
        for h in headers:
            self.cell(col_w, 7, h, border=1, fill=True, align="C")
        self.ln()
        self.set_font("Helvetica", "", 9)
        self.set_text_color(15, 23, 42)
        for r in rows:
            for val in r:
                self.cell(col_w, 6.5, str(val).encode("latin-1", "replace").decode("latin-1"), border=1, align="C")
            self.ln()
        self.ln(4)


def build_pdf(out_path: Path) -> None:
    pdf = IIITReportPDF()
    pdf.set_auto_page_break(auto=True, margin=18)

    # Title Page (IIIT Raichur Outlook)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 8, "Indian Institute of Information Technology Raichur", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 6, "Department of Artificial Intelligence and Data Science", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_draw_color(*NAVY)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(14)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "COURSE PROJECT REPORT", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, "Big Data Analytics", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(pdf.epw, 10, "Global News Intelligence & Event Discovery Platform", align="C")
    pdf.ln(2)
    pdf.set_font("Helvetica", "I", 12)
    pdf.set_text_color(51, 65, 85)
    pdf.multi_cell(pdf.epw, 7, "Distributed NLP-Based Event Detection, Topic Evolution and Geospatial Narrative Analysis", align="C")
    pdf.ln(10)

    pdf.set_font("Helvetica", "", 10.5)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(pdf.epw, 6, "Submitted in partial fulfilment of the requirements of the course\nBig Data Analytics\nBachelor of Technology, Semester VII", align="C")
    pdf.ln(12)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Submitted by", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.add_table(
        ["Name", "Roll Number", "Programme"],
        [["B Vasudevareddy", "AD23B1013", "Artificial Intelligence and Data Science"]],
    )

    pdf.ln(18)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 6, "Indian Institute of Information Technology Raichur", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 6, "Raichur, Karnataka, India | Academic Year 2026-2027 | December 2026", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.is_title_page = False

    # Acknowledgment & Abstract
    pdf.chapter_title("Front Matter", "Acknowledgment & Abstract")
    pdf.section_title("Acknowledgment")
    pdf.body_text("We express our sincere gratitude to the Department of Artificial Intelligence and Data Science, Indian Institute of Information Technology Raichur, for providing the academic environment and computing resources to carry out this Big Data Analytics project.")
    pdf.section_title("Abstract")
    pdf.body_text(
        "This project presents a modular Big Data Analytics platform built on Apache Spark (PySpark 4.3.0), Apache Parquet, DuckDB (2.0.1), SQLite, Scikit-learn (1.10.0), Plotly (7.2.0), and Streamlit (1.68.0) to process the GDELT 1.0 Reduced Event Dataset (6.13 GB, 87,298,046 records, 1979-2013). On a Windows 11 CPU-only laptop (15.73 GiB RAM), the pipeline ingests 87,297,400 valid records (quarantining 646 malformed rows in 1,289.06s), cleans 86,487,552 records (322.09s) into Year-partitioned Snappy Parquet, executes distributed CAMEO/actor/geospatial aggregations, compares NMF, MiniBatchKMeans, and LDA on a 10,000-row sample, detects significant/anomalous patterns, and serves a 7-page Streamlit dashboard backed by zero-copy DuckDB views."
    )

    # Chapter 1-2: Introduction & Dataset
    pdf.chapter_title("Chapter 1", "Introduction & Dataset Overview")
    pdf.body_text("GDELT.MASTERREDUCEDV2.TXT contains 87,298,046 structured event records across 17 tab-delimited fields (Date, Source, Target, CAMEOCode, NumEvents, NumArts, QuadClass, Goldstein, and Source/Target/Action GeoType, Lat, Long). It does NOT contain raw news article text or headlines; Goldstein (-10 to +10) is an event-level cooperation/conflict indicator, not article sentiment.")
    pdf.add_table(
        ["Stage", "Input Records", "Output Records", "Duration (s)"],
        [
            ["Stage 3: Ingestion", "87,298,046", "87,297,400 (+646 quar.)", "1,289.06"],
            ["Stage 4: Cleaning", "87,297,400", "86,487,552 (-809,848)", "322.09"],
        ],
    )
    pdf.add_figure(FIG / "fig1_pipeline_accounting.png", "Figure 1.1: GDELT 1.0 Pipeline Record Accounting (87.3M -> 86.5M).")

    # Chapter 3: EDA
    pdf.chapter_title("Chapter 2", "Exploratory Data Analysis (1979-2013)")
    pdf.body_text("Distributed Spark EDA generated 7 summary CSVs and 5 Plotly HTML charts over all 86,487,552 cleaned records, capturing long-term event volume growth and mean Goldstein stability trends.")
    pdf.add_figure(FIG / "fig2_yearly_event_trends.png", "Figure 2.1: Yearly Event Volume and Mean Goldstein Score (1979-2013).")

    # Chapter 4: Stage 5 Structured Event Intelligence
    pdf.chapter_title("Chapter 3", "Structured Event & Actor Intelligence")
    pdf.body_text("Stage 5 executed full-dataset Spark aggregations over 86.5M records: 24 CAMEO-QuadClass category rows (21 root codes), 500 top Source->Target edges, 105 actor centrality profiles, and 730 yearly CAMEO trends. A 5,000-row TF-IDF + MiniBatchKMeans (k=8) benchmark ran in 29.8s (Silhouette 0.1135).")
    pdf.add_figure(FIG / "fig3_cameo_quadclass.png", "Figure 3.1: Top 10 CAMEO Root Categories and QuadClass Distribution (Full 86.5M).")
    pdf.add_figure(FIG / "fig4_top_actors.png", "Figure 3.2: Top 15 Actors by Weighted Interaction Degree (Top-500 Edge Network).")

    # Chapter 5: Stage 6 Topic Modelling
    pdf.chapter_title("Chapter 4", "Topic Modelling & Semantic Intelligence")
    pdf.body_text("Stage 6 compared MiniBatchKMeans (best Silhouette 0.1865 at k=4), NMF (reconstruction error 63.08 -> 59.39), and LDA (perplexity 107.39 -> 96.72) on a 5,000-row sample. The 10,000-row NMF pipeline assigned 6 topics from the first Parquet partition (Year=2013 only; sample-limited).")
    pdf.add_figure(FIG / "fig5_topic_distribution.png", "Figure 4.1: Stage 6 NMF Topic Distribution (10,000-Row Sample, Year=2013).")
    pdf.add_figure(FIG / "fig6_topic_model_comparison.png", "Figure 4.2: Stage 6 Model Comparison: NMF Reconstruction Error & LDA Perplexity.")

    # Chapter 6: Stage 7 Event Discovery & Geospatial
    pdf.chapter_title("Chapter 5", "Event Discovery & Geospatial Hotspots")
    pdf.body_text("Stage 7 implemented 6 modules: significant event detection (730 rows), emerging patterns (730 rows), actor profiles (105 rows), Isolation Forest anomalies (730 rows), related categories (72 rows), and Spark 1-degree geographic grid hotspots (500 cells aggregated over all 86.5M cleaned records).")
    pdf.add_figure(FIG / "fig7_geographic_hotspots.png", "Figure 5.1: Global Event Hotspot Grid (Top 500 Cells, Full 86.5M Spark Aggregation).")

    # Chapter 7: Storage, Dashboard, Validation & Conclusion
    pdf.chapter_title("Chapter 6", "Storage, Dashboard, Validation & Conclusion")
    pdf.body_text(
        "Stage 9 consolidated outputs into Year-partitioned Snappy Parquet, DuckDB (analytics.duckdb: 13 zero-copy views + 8 bounded vw_* views), and SQLite (metadata.sqlite: 13 registry entries; pipeline_runs and data_lineage currently 0 rows). Stage 10 delivered a 7-page Streamlit 1.68.0 dashboard (HTTP 200 verified). Stage 11 validated cross-stage contracts with 45 passed, 0 failed, 0 skipped, and 61 benign Pandas 3.1.2 warnings in 118.99s."
    )
    pdf.section_title("References (IEEE)")
    pdf.body_text(
        "[1] K. Leetaru and P. A. Schrodt, 'GDELT: Global Data on Events, Location, and Tone, 1979-2012,' ISA Annual Convention, 2013.\n"
        "[2] M. Zaharia et al., 'Apache Spark: A Unified Engine for Big Data Processing,' Commun. ACM, vol. 59, no. 11, pp. 56-65, 2016.\n"
        "[3] M. Raasveldt and H. Muhleisen, 'DuckDB: an Embeddable Analytical Database,' Proc. ACM SIGMOD, 2019.\n"
        "[4] F. Pedregosa et al., 'Scikit-learn: Machine Learning in Python,' JMLR, vol. 12, pp. 2825-2830, 2011."
    )

    pdf.output(str(out_path))


def build_docx(out_path: Path) -> None:
    doc = Document()
    h = doc.add_heading("Indian Institute of Information Technology Raichur", level=0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph("Department of Artificial Intelligence and Data Science\nCOURSE PROJECT REPORT — Big Data Analytics")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    t = doc.add_heading("Global News Intelligence & Event Discovery Platform", level=1)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Submitted by: B Vasudevareddy (AD23B1013) | Academic Year 2026-2027 | December 2026").alignment = WD_ALIGN_PARAGRAPH.CENTER

    sections = [
        ("Abstract", "End-to-end PySpark 4.3.0, Parquet, DuckDB 2.0.1, SQLite, Scikit-learn, and Streamlit 1.68.0 platform processing 87,298,046 GDELT 1.0 records (86,487,552 cleaned).", FIG / "fig1_pipeline_accounting.png"),
        ("Exploratory Data Analysis (1979-2013)", "Distributed Spark EDA over 86.5M cleaned records.", FIG / "fig2_yearly_event_trends.png"),
        ("Structured Event & Actor Intelligence", "Full-dataset CAMEO/QuadClass aggregations and top-500 actor interaction network.", FIG / "fig3_cameo_quadclass.png"),
        ("Top Actors", "Top 15 actors by weighted interaction degree.", FIG / "fig4_top_actors.png"),
        ("Topic Modelling (10k Sample, Year=2013)", "NMF, MiniBatchKMeans, and LDA comparison on structured-event descriptions.", FIG / "fig5_topic_distribution.png"),
        ("Topic Model Comparison", "NMF reconstruction error and LDA perplexity across k=4, 6, 8.", FIG / "fig6_topic_model_comparison.png"),
        ("Geospatial Event Hotspots (Full 86.5M)", "Top 500 1-degree spatial grid cells aggregated in Spark.", FIG / "fig7_geographic_hotspots.png"),
    ]
    for title, text, img in sections:
        doc.add_heading(title, level=1)
        doc.add_paragraph(text)
        if img.exists():
            doc.add_picture(str(img), width=Inches(6.0))
    doc.save(str(out_path))


if __name__ == "__main__":
    build_pdf(BASE / "Global_News_Intelligence_Project_Report.pdf")
    build_docx(BASE / "Global_News_Intelligence_Project_Report.docx")
    print("Built IIIT Raichur styled PDF and DOCX with 7 embedded figures.")
