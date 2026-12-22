"""Generate DOCX, PDF, and 18-slide PPTX from Stage 12 Markdown report."""

from pathlib import Path
from docx import Document
from fpdf import FPDF
from pptx import Presentation
from pptx.util import Inches, Pt

BASE = Path("reports/stage12")
MD_PATH = BASE / "Global_News_Intelligence_Project_Report.md"


def build_docx(md_text: str, out_path: Path) -> None:
    doc = Document()
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            doc.add_heading(s[2:], level=0)
        elif s.startswith("## "):
            doc.add_heading(s[3:], level=1)
        elif s.startswith("### "):
            doc.add_heading(s[4:], level=2)
        elif s and s != "---":
            doc.add_paragraph(s)
    doc.save(str(out_path))


def build_pdf(md_text: str, out_path: Path) -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for line in md_text.splitlines():
        s = line.strip()
        if not s or s == "---":
            pdf.ln(3)
            continue
        safe = s.encode("latin-1", "replace").decode("latin-1")
        pdf.set_x(pdf.l_margin)
        if s.startswith("# "):
            pdf.set_font("Helvetica", "B", 16)
            pdf.multi_cell(pdf.epw, 8, safe[2:])
            pdf.set_font("Helvetica", size=11)
        elif s.startswith("## "):
            pdf.set_font("Helvetica", "B", 13)
            pdf.multi_cell(pdf.epw, 7, safe[3:])
            pdf.set_font("Helvetica", size=11)
        elif s.startswith("### "):
            pdf.set_font("Helvetica", "B", 11)
            pdf.multi_cell(pdf.epw, 6, safe[4:])
            pdf.set_font("Helvetica", size=11)
        else:
            pdf.multi_cell(pdf.epw, 6, safe)
    pdf.output(str(out_path))


SLIDES = [
    ("Global News Intelligence & Event Discovery Platform", "Distributed NLP-Based Event Detection, Topic Evolution & Geospatial Narrative Analysis", "Introduce the project title, subtitle, and B.Tech Big Data Analytics scope."),
    ("Project Overview", "End-to-end PySpark + DuckDB + Streamlit platform processing 87.3M GDELT 1.0 records (1979-2013).", "Summarize the 11-stage pipeline from raw TSV to interactive dashboard."),
    ("Problem Statement & Motivation", "Processing 6.13 GB / 87.3M records on a 15.73 GiB RAM CPU-only Windows 11 laptop.", "Explain why Pandas fails at 87.3M rows and why PySpark + Parquet is required."),
    ("Dataset Overview (GDELT 1.0 Reduced)", "87,298,046 rows, 17 tab-delimited fields. Structured events only (no article text/headlines).", "Emphasize the critical limitation: Goldstein is event impact, not article sentiment."),
    ("Big Data Challenges", "Memory constraints (15.73 GiB RAM), short/malformed TSV rows, Spark 4.3 ANSI date parsing.", "Highlight how PERMISSIVE mode, try_to_date, and Year partitioning solved these."),
    ("System Architecture", "GDELT TSV -> PySpark Ingestion -> Cleaning -> Stage 5-7 Analytics -> DuckDB/SQLite -> Streamlit.", "Walk through the modular src/ package architecture."),
    ("Ingestion & Data Cleaning (Stages 3-4)", "Ingested: 87,297,400 valid + 646 quarantined (1,289.06s). Cleaned: 86,487,552 (322.09s).", "Present exact verified ingestion and cleaning metrics."),
    ("Exploratory Data Analysis (Stage 4)", "7 distributed EDA CSVs and 5 Plotly HTML charts covering 1979-2013.", "Discuss yearly trends, QuadClass, CAMEO, and actor interactions."),
    ("Structured Event Intelligence (Stage 5)", "Full-data aggregations (24 categories, 500 edges, 105 actors) + 5k TF-IDF/KMeans (Silhouette 0.1135).", "Distinguish full-data aggregations from the 5k sample benchmark."),
    ("Topic Modelling (Stage 6)", "Compared MiniBatchKMeans, NMF, LDA. 10k-row NMF pipeline (Year=2013 sample only).", "Explicitly state the 10k-row / 2013-only sample limitation."),
    ("Event Discovery & Geospatial (Stage 7)", "Significant events (730), anomalies (730), emerging (730), and 500 Spark 1-deg geo hotspots.", "Explain that 5 modules used Stage 5 aggregates and geo used 86.5M Parquet."),
    ("Storage Architecture (Stage 9)", "Parquet + DuckDB (13 zero-copy views, 8 vw_* views) + SQLite metadata.", "Note that pipeline_runs and data_lineage are currently 0 rows."),
    ("Interactive Dashboard (Stage 10)", "7-page Streamlit 1.68.0 + Plotly 7.2.0 app with st.cache_data(ttl=300) and HTTP 200 verified.", "Describe the 7 pages and bounded DuckDB query service."),
    ("Experimental Results Summary", "87.3M -> 86.5M records processed; 100% DuckDB-to-CSV view consistency.", "Recap key numbers with exact execution scopes."),
    ("Testing & Validation (Stage 11)", "45 passed, 0 failed, 0 skipped, 61 benign Pandas 3.1.2 warnings in 118.99s.", "Highlight the 3 new cross-stage synthetic integration tests."),
    ("Limitations", "No raw article text; Stage 6 2013-only sample; Stage 8 benchmarks unexecuted; no browser click test.", "Be transparent about all verified limitations."),
    ("Future Work", "Multi-year stratified topic sampling, automated lineage logging, Stage 8 full benchmarks.", "Outline realistic next steps."),
    ("Conclusion & Q&A", "Reproducible, resource-aware Big Data Analytics system on consumer hardware. Thank you!", "Invite evaluator questions."),
]


def build_pptx(out_path: Path) -> None:
    prs = Presentation()
    for idx, (title, body, notes) in enumerate(SLIDES):
        layout = prs.slide_layouts[0] if idx == 0 else prs.slide_layouts[1]
        slide = prs.slides.add_slide(layout)
        slide.shapes.title.text = title
        if idx == 0:
            slide.placeholders[1].text = body
        else:
            tf = slide.placeholders[1].text_frame
            tf.text = body
            for p in tf.paragraphs:
                p.font.size = Pt(20)
        slide.notes_slide.notes_text_frame.text = notes
    prs.save(str(out_path))


if __name__ == "__main__":
    md_text = MD_PATH.read_text(encoding="utf-8")
    build_docx(md_text, BASE / "Global_News_Intelligence_Project_Report.docx")
    build_pdf(md_text, BASE / "Global_News_Intelligence_Project_Report.pdf")
    build_pptx(BASE / "Global_News_Intelligence_Project_Presentation.pptx")
    print("Generated DOCX, PDF, and 18-slide PPTX successfully.")
