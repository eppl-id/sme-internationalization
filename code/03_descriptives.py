"""
03_descriptives.py
------------------
Summary statistics and exploratory figures for the R&D intensity project.

Input:  data/processed/panel_clean.parquet

Output:
    data/processed/panel_with_vars.parquet
    output/tables/summary_statistics.csv
    output/figures/correlation_matrix.png
    output/figures/main_relationship.png
    output/figures/sample_composition.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ── Style ─────────────────────────────────────────────────────────────────────
plt.rcParams.update({"figure.dpi": 150, "font.family": "sans-serif"})
WU_BLUE = "#002f5f"
WU_RED = "#c8102e"

# ── Paths ─────────────────────────────────────────────────────────────────────
DATA_PATH = Path("data/processed/panel_clean.parquet")
PROCESSED_PATH = Path("data/processed")
TABLE_PATH = Path("output/tables")
FIGURE_PATH = Path("output/figures")

PROCESSED_PATH.mkdir(parents=True, exist_ok=True)
TABLE_PATH.mkdir(parents=True, exist_ok=True)
FIGURE_PATH.mkdir(parents=True, exist_ok=True)

# ── Helper functions ──────────────────────────────────────────────────────────
def winsorize_series(s: pd.Series, lower: float = 0.01, upper: float = 0.99) -> pd.Series:
    """Winsorize a pandas Series at given quantiles."""
    lo = s.quantile(lower)
    hi = s.quantile(upper)
    return s.clip(lower=lo, upper=hi)


def require_columns(df: pd.DataFrame, required_cols: list[str]) -> None:
    """Stop script if required columns are missing."""
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


# ── Load ──────────────────────────────────────────────────────────────────────
df = pd.read_parquet(DATA_PATH)

# Make sure all column names are lowercase
df.columns = df.columns.str.lower()

print(f"Loaded {len(df):,} observations | {df['gvkey'].nunique():,} firms")

# ── 1. Construct variables ────────────────────────────────────────────────────
required = ["gvkey", "fyear", "nicon", "at", "xrd", "dltt", "dlc", "seq"]
require_columns(df, required)

# Convert main variables to numeric
for col in ["nicon", "at", "xrd", "dltt", "dlc", "seq"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Basic filters for valid accounting ratios
df = df.dropna(subset=["gvkey", "fyear", "nicon", "at", "seq"]).copy()
df = df[(df["at"] > 0) & (df["seq"] > 0)].copy()

# Missing R&D is treated as zero R&D disclosure
df["xrd"] = df["xrd"].fillna(0)

# Missing debt components are treated as zero
df["dltt"] = df["dltt"].fillna(0)
df["dlc"] = df["dlc"].fillna(0)

# Main variables
df["roa"] = df["nicon"] / df["at"]
df["rd_intensity"] = df["xrd"] / df["at"]
df["firm_size"] = np.log(df["at"])
df["ln_at"] = df["firm_size"]
df["leverage"] = (df["dltt"] + df["dlc"]) / df["seq"]
df["rd_x_size"] = df["rd_intensity"] * df["firm_size"]

# Replace impossible infinite values with missing
df = df.replace([np.inf, -np.inf], np.nan)

# Drop rows missing core analysis variables
analysis_vars = ["roa", "rd_intensity", "firm_size", "leverage", "rd_x_size"]
df = df.dropna(subset=analysis_vars).copy()

# Winsorize continuous variables to reduce influence of extreme outliers
for col in ["roa", "rd_intensity", "leverage"]:
    df[col] = winsorize_series(df[col])

# Sort and save processed panel with variables
df = df.sort_values(["gvkey", "fyear"]).reset_index(drop=True)
df.to_parquet(PROCESSED_PATH / "panel_with_vars.parquet", index=False)

print(
    f"Saved panel_with_vars.parquet | "
    f"{len(df):,} observations | {df['gvkey'].nunique():,} firms"
)

# ── 2. Summary Statistics ─────────────────────────────────────────────────────
VAR_LABELS = {
    "roa": "ROA",
    "rd_intensity": "R&D Intensity",
    "firm_size": "Firm Size (log assets)",
    "leverage": "Leverage",
    "rd_x_size": "R&D × Firm Size",
}

summary = (
    df[list(VAR_LABELS.keys())]
    .rename(columns=VAR_LABELS)
    .describe(percentiles=[0.25, 0.5, 0.75])
    .T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
    .round(3)
)

print("\n=== Summary Statistics ===")
print(summary.to_string())

summary.to_csv(TABLE_PATH / "summary_statistics.csv")
print("Saved summary_statistics.csv")

# ── 3. Correlation Matrix ─────────────────────────────────────────────────────
corr_vars = list(VAR_LABELS.keys())
corr = df[corr_vars].rename(columns=VAR_LABELS).corr().round(2)

fig, ax = plt.subplots(figsize=(8, 6))
im = ax.imshow(corr, vmin=-1, vmax=1)

ax.set_xticks(np.arange(len(corr.columns)))
ax.set_yticks(np.arange(len(corr.index)))
ax.set_xticklabels(corr.columns, rotation=45, ha="right")
ax.set_yticklabels(corr.index)

for i in range(len(corr.index)):
    for j in range(len(corr.columns)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)

ax.set_title("Correlation Matrix — Key Variables", fontsize=13, pad=12, color=WU_BLUE)
fig.colorbar(im, ax=ax, shrink=0.8)
fig.tight_layout()
fig.savefig(FIGURE_PATH / "correlation_matrix.png", dpi=150, bbox_inches="tight")
plt.close()

print("Saved correlation_matrix.png")

# ── 4. Main relationship: R&D Intensity and ROA ───────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Left: R&D intensity vs ROA for R&D-active observations
df_active = df[df["rd_intensity"] > 0].copy()

if len(df_active) > 0:
    axes[0].scatter(
        df_active["rd_intensity"],
        df_active["roa"],
        alpha=0.08,
        s=6,
        color=WU_BLUE,
    )

    bins = pd.cut(df_active["rd_intensity"], bins=20)
    bin_means = df_active.groupby(bins, observed=True)[["rd_intensity", "roa"]].mean()

    axes[0].plot(
        bin_means["rd_intensity"],
        bin_means["roa"],
        color=WU_RED,
        lw=2.5,
        label="Bin mean",
    )

axes[0].set_xlabel("R&D Intensity")
axes[0].set_ylabel("ROA")
axes[0].set_title("R&D Intensity vs. ROA", color=WU_BLUE)
axes[0].legend()

# Right: median ROA by firm size tercile and R&D activity
df_plot = df.copy().reset_index(drop=True)
df_plot["rd_active"] = np.where(df_plot["rd_intensity"] > 0, "R&D active", "No R&D")
df_plot["size_tercile"] = pd.qcut(
    df_plot["firm_size"],
    q=3,
    labels=["Small", "Medium", "Large"],
    duplicates="drop",
)

median_roa = (
    df_plot.groupby(["size_tercile", "rd_active"], observed=True)["roa"]
    .median()
    .unstack()
)

median_roa.plot(kind="bar", ax=axes[1])
axes[1].set_xlabel("Firm Size Group")
axes[1].set_ylabel("Median ROA")
axes[1].set_title("Median ROA by Firm Size and R&D Activity", color=WU_BLUE)
axes[1].tick_params(axis="x", rotation=0)
axes[1].legend(title="R&D Status")

fig.suptitle(
    "R&D Intensity and Firm Performance — EUR-Reporting Listed Firms",
    fontsize=13,
    y=1.02,
    color=WU_BLUE,
)
fig.tight_layout()
fig.savefig(FIGURE_PATH / "main_relationship.png", dpi=150, bbox_inches="tight")
plt.close()

print("Saved main_relationship.png")

# ── 5. Sample Composition ─────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 4))

if "loc" in df.columns:
    country_counts = df["loc"].value_counts().head(10)
    axes[0].barh(country_counts.index[::-1], country_counts.values[::-1], color=WU_BLUE)
    axes[0].set_xlabel("Firm-year observations")
    axes[0].set_title("Top 10 Countries in Sample", color=WU_BLUE)
else:
    axes[0].text(0.5, 0.5, "Country variable not available", ha="center", va="center")
    axes[0].set_axis_off()

year_counts = df["fyear"].value_counts().sort_index()
axes[1].bar(year_counts.index, year_counts.values, color=WU_BLUE)
axes[1].set_xlabel("Fiscal Year")
axes[1].set_ylabel("Observations")
axes[1].set_title("Sample Coverage by Year", color=WU_BLUE)

fig.tight_layout()
fig.savefig(FIGURE_PATH / "sample_composition.png", dpi=150, bbox_inches="tight")
plt.close()

print("Saved sample_composition.png")

print("\nDescriptives complete. Check output/tables/, output/figures/, and data/processed/")
