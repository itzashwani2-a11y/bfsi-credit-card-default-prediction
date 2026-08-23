import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "outputs" / "tables"
FIG = ROOT / "outputs" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

BLUE = "#2a78d6"; ORANGE = "#eb6834"; RED = "#e34948"
INK = "#0b0b0b"; INK_2 = "#52514e"; GRID = "#e5e4e0"; SURFACE = "#fcfcfb"
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "axes.edgecolor": GRID,
    "axes.labelcolor": INK_2, "axes.titlecolor": INK, "text.color": INK,
    "xtick.color": INK_2, "ytick.color": INK_2, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "grid.color": GRID, "grid.linewidth": 0.8,
})

def style(ax, ylabel=""):
    ax.grid(axis="y", alpha=0.7, zorder=0); ax.set_axisbelow(True)
    ax.set_ylabel(ylabel, fontsize=9); ax.tick_params(length=0)

def fig_utilization():
    d = pd.read_csv(TAB / "q2_utilization_band.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    colors = [BLUE, BLUE, ORANGE, RED]
    bars = ax.bar(d["utilization_band"], d["default_rate_pct"], color=colors, width=0.55, zorder=3)
    for b, v in zip(bars, d["default_rate_pct"]):
        ax.text(b.get_x()+b.get_width()/2, v*1.03, f"{v:.1f}%", ha="center", va="bottom", fontsize=9, color=INK_2)
    style(ax, "default rate (%)")
    ax.set_ylim(0, d["default_rate_pct"].max()*1.25)
    ax.set_title("Default rate climbs sharply above 60% utilization", fontsize=12, loc="left", pad=12)
    fig.tight_layout(); fig.savefig(FIG/"01_utilization_band.png", dpi=150, bbox_inches="tight"); plt.close(fig)

def fig_past_due():
    d = pd.read_csv(TAB / "q3_past_due_bucket.csv")
    fig, ax = plt.subplots(figsize=(7, 4.4))
    colors = [BLUE, ORANGE, RED]
    bars = ax.bar(d["past_due_bucket"], d["default_rate_pct"], color=colors, width=0.5, zorder=3)
    for b, v in zip(bars, d["default_rate_pct"]):
        ax.text(b.get_x()+b.get_width()/2, v*1.03, f"{v:.1f}%", ha="center", va="bottom", fontsize=9, color=INK_2)
    style(ax, "default rate (%)")
    ax.set_ylim(0, d["default_rate_pct"].max()*1.25)
    ax.set_title("Past-due history is the strongest single risk signal", fontsize=12, loc="left", pad=12)
    fig.tight_layout(); fig.savefig(FIG/"02_past_due_bucket.png", dpi=150, bbox_inches="tight"); plt.close(fig)

def fig_employment():
    d = pd.read_csv(TAB / "q5_employment_ranking.csv").sort_values("default_rate_pct")
    fig, ax = plt.subplots(figsize=(7, 4.2))
    colors = [BLUE, ORANGE, RED]
    bars = ax.barh(d["employment_type"], d["default_rate_pct"], color=colors, height=0.5, zorder=3)
    for i, v in enumerate(d["default_rate_pct"]):
        ax.text(v*1.02, i, f"{v:.1f}%", va="center", fontsize=9, color=INK_2)
    ax.grid(axis="x", alpha=0.7, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.set_title("Default rate by employment type", fontsize=12, loc="left", pad=12)
    fig.tight_layout(); fig.savefig(FIG/"03_employment_type.png", dpi=150, bbox_inches="tight"); plt.close(fig)

if __name__ == "__main__":
    fig_utilization(); fig_past_due(); fig_employment()
    print("figures written")
