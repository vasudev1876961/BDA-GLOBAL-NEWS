"""Generate publication-quality 300 DPI PNG figures from actual Stage 3-7 outputs."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

FIG_DIR = Path("reports/stage12/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.8,
    "grid.color": "#cbd5e1",
    "grid.linestyle": "--",
    "grid.alpha": 0.6,
})

NAVY = "#1b365d"
TEAL = "#0f766e"
AMBER = "#b45309"


def main() -> None:
    # 1. Pipeline Record Accounting
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    stages = ["Raw TSV\n(Stage 3 Input)", "Ingested Parquet\n(Valid/Padded)", "Cleaned Parquet\n(Stage 4 Output)"]
    counts = [87_298_046 / 1e6, 87_297_400 / 1e6, 86_487_552 / 1e6]
    bars = ax.bar(stages, counts, color=[NAVY, TEAL, "#2563eb"], width=0.5)
    ax.set_ylabel("Records (Millions)")
    ax.set_title("GDELT 1.0 Pipeline Record Accounting (87.3M -> 86.5M)")
    ax.set_ylim(84, 88.5)
    ax.grid(axis="y")
    for b, v in zip(bars, counts):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v:.2f}M", ha="center", fontsize=9, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_pipeline_accounting.png", dpi=300)
    plt.close(fig)

    # 2. Yearly Event Volume & Mean Goldstein (1979-2013)
    ydf = pd.read_csv("data/processed/eda/yearly_event_counts.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.8))
    ax1.plot(ydf["Year"], ydf["record_count"] / 1e6, marker="o", markersize=3, color=NAVY, linewidth=1.8)
    ax1.set_title("Yearly Event Volume (1979-2013)")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Records (Millions)")
    ax1.grid(True)

    ax2.plot(ydf["Year"], ydf["avg_goldstein"], marker="s", markersize=3, color=TEAL, linewidth=1.8)
    ax2.set_title("Mean Goldstein Score Over Time")
    ax2.set_xlabel("Year")
    ax2.set_ylabel("Mean Goldstein (-10 to +10)")
    ax2.grid(True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_yearly_event_trends.png", dpi=300)
    plt.close(fig)

    # 3. Top 10 CAMEO Categories & QuadClass
    cdf = pd.read_csv("data/processed/stage5/event_category_counts.csv")
    top_c = cdf.groupby("cameo_root_label", as_index=False)["record_count"].sum().nlargest(10, "record_count").sort_values("record_count")
    qc = cdf.groupby("quadclass_label", as_index=False)["record_count"].sum().sort_values("record_count")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.0))
    ax1.barh(top_c["cameo_root_label"], top_c["record_count"] / 1e6, color=NAVY)
    ax1.set_xlabel("Records (Millions)")
    ax1.set_title("Top 10 CAMEO Root Categories (Full 86.5M)")
    ax1.grid(axis="x")

    ax2.barh(qc["quadclass_label"], qc["record_count"] / 1e6, color=TEAL)
    ax2.set_xlabel("Records (Millions)")
    ax2.set_title("QuadClass Distribution (Full 86.5M)")
    ax2.grid(axis="x")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_cameo_quadclass.png", dpi=300)
    plt.close(fig)

    # 4. Top 15 Actors
    adf = pd.read_csv("data/processed/stage5/actor_centrality.csv").head(15).sort_values("total_weight")
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.barh(adf["actor"], adf["total_weight"] / 1e3, color=NAVY)
    ax.set_xlabel("Weighted Degree (Thousands, Top-500 Edge Network)")
    ax.set_title("Top 15 Actors by Weighted Interaction Degree")
    ax.grid(axis="x")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_top_actors.png", dpi=300)
    plt.close(fig)

    # 5. Stage 6 Topic Distribution (10k sample)
    tdf = pd.read_csv("data/processed/stage6/topic_profiles/topic_profiles.csv").sort_values("record_count")
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    ax.barh(tdf["topic_label"], tdf["record_count"], color=TEAL)
    ax.set_xlabel("Assigned Records (10,000-Row Sample, Year=2013)")
    ax.set_title("Stage 6 NMF Topic Distribution (Sample-Limited)")
    ax.grid(axis="x")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_topic_distribution.png", dpi=300)
    plt.close(fig)

    # 6. Stage 6 Topic Model Comparison
    mdf = pd.read_csv("data/processed/stage6/benchmarks/topic_model_comparison.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 3.6))
    nmf = mdf[mdf["model"] == "NMF"]
    lda = mdf[mdf["model"] == "LDA"]
    ax1.plot(nmf["k"], nmf["reconstruction_err"], marker="o", color=NAVY, linewidth=2)
    ax1.set_title("NMF Reconstruction Error vs. k (5k Sample)")
    ax1.set_xlabel("Number of Topics (k)")
    ax1.set_ylabel("Reconstruction Error")
    ax1.grid(True)

    ax2.plot(lda["k"], lda["perplexity"], marker="s", color=AMBER, linewidth=2)
    ax2.set_title("LDA Perplexity vs. k (5k Sample)")
    ax2.set_xlabel("Number of Topics (k)")
    ax2.set_ylabel("Perplexity")
    ax2.grid(True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig6_topic_model_comparison.png", dpi=300)
    plt.close(fig)

    # 7. Stage 7 Geographic Hotspots (500 1-deg grid cells)
    gdf = pd.read_csv("data/processed/stage7/geospatial_intelligence/geographic_event_hotspots.csv")
    fig, ax = plt.subplots(figsize=(9.5, 4.3))
    sc = ax.scatter(
        gdf["lon_grid"], gdf["lat_grid"],
        s=gdf["record_count"] / gdf["record_count"].max() * 180 + 8,
        c=gdf["avg_goldstein"], cmap="RdBu", vmin=-6, vmax=6, alpha=0.75, edgecolors="#1e293b", linewidths=0.4
    )
    plt.colorbar(sc, ax=ax, label="Mean Goldstein Score")
    ax.set_xlim(-180, 180)
    ax.set_ylim(-65, 80)
    ax.set_xlabel("Longitude (1-Degree Grid)")
    ax.set_ylabel("Latitude (1-Degree Grid)")
    ax.set_title("Global Event Hotspot Grid (Top 500 Cells, Full 86.5M Spark Aggregation)")
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig7_geographic_hotspots.png", dpi=300)
    plt.close(fig)

    print("Generated 7 report figures in", FIG_DIR)


if __name__ == "__main__":
    main()
