"""
04_regression.py
----------------
Regression models for the R&D intensity project.

Input:
    data/processed/panel_with_vars.parquet

Output:
    output/tables/regression_results.csv

Models
------
(1) OLS:       ROA ~ R&D intensity + firm size + leverage
(2) TWFE:      ROA ~ R&D intensity + firm size + leverage + firm FE + year FE
(3) TWFE+H2:   ROA ~ R&D intensity + firm size + R&D × firm size + leverage
               + firm FE + year FE

Estimator:
    linearmodels PooledOLS and PanelOLS.
    Standard errors are clustered at firm level for the panel models.

Reading results
---------------
H1 supported if:
    β(rd_intensity) < 0 and statistically significant in Model (2)

H2 supported if:
    β(rd_x_size) > 0 and statistically significant in Model (3)

Stars:
    *** p<0.01, ** p<0.05, * p<0.10
"""

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS, PooledOLS

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
DATA_PATH = Path("data/processed/panel_with_vars.parquet")
TABLE_PATH = Path("output/tables")
TABLE_PATH.mkdir(parents=True, exist_ok=True)

# ── Load data ─────────────────────────────────────────────────────────────────
df = pd.read_parquet(DATA_PATH)
df.columns = df.columns.str.lower()

required_cols = [
    "gvkey",
    "fyear",
    "roa",
    "rd_intensity",
    "firm_size",
    "leverage",
    "rd_x_size",
]

missing = [c for c in required_cols if c not in df.columns]
if missing:
    raise ValueError(f"Missing required columns in panel_with_vars.parquet: {missing}")

# Keep only required analysis variables and remove invalid values
analysis_cols = required_cols
df = df[analysis_cols].replace([np.inf, -np.inf], np.nan).dropna().copy()

# linearmodels requires MultiIndex: entity, time
df = df.set_index(["gvkey", "fyear"]).sort_index()

print(
    f"Panel: {len(df):,} obs | "
    f"{df.index.get_level_values('gvkey').nunique():,} firms | "
    f"{df.index.get_level_values('fyear').nunique():,} years"
)

# ── Helper functions ──────────────────────────────────────────────────────────
def add_constant(data: pd.DataFrame) -> pd.DataFrame:
    """Add constant for pooled OLS."""
    data = data.copy()
    data["const"] = 1.0
    cols = ["const"] + [c for c in data.columns if c != "const"]
    return data[cols]


def run_ols(dep: str, indep: list[str]):
    """Estimate pooled OLS with robust standard errors."""
    sub = df[[dep, *indep]].dropna()
    y = sub[dep]
    x = add_constant(sub[indep])
    mod = PooledOLS(y, x)
    return mod.fit(cov_type="robust")


def run_twfe(dep: str, indep: list[str]):
    """Estimate two-way fixed effects with firm-clustered standard errors."""
    sub = df[[dep, *indep]].dropna()
    formula = f"{dep} ~ {' + '.join(indep)} + EntityEffects + TimeEffects"
    mod = PanelOLS.from_formula(formula, data=sub, drop_absorbed=True)
    return mod.fit(cov_type="clustered", cluster_entity=True)


def stars_from_pvalue(pval: float) -> str:
    """Return significance stars."""
    if pval < 0.01:
        return "***"
    if pval < 0.05:
        return "**"
    if pval < 0.10:
        return "*"
    return ""


def format_coef(res, var: str) -> str:
    """Format coefficient and standard error in one table cell."""
    if var not in res.params.index:
        return ""
    coef = res.params[var]
    se = res.std_errors[var]
    pval = res.pvalues[var]
    stars = stars_from_pvalue(pval)
    return f"{coef:.3f}{stars}\n({se:.3f})"


# ── Estimate models ───────────────────────────────────────────────────────────
print("\nEstimating models...")

res1 = run_ols("roa", ["rd_intensity", "firm_size", "leverage"])
print("  Model (1) OLS done")

res2 = run_twfe("roa", ["rd_intensity", "firm_size", "leverage"])
print("  Model (2) TWFE done")

res3 = run_twfe("roa", ["rd_intensity", "firm_size", "rd_x_size", "leverage"])
print("  Model (3) TWFE+H2 done")

models = {
    "(1) OLS": res1,
    "(2) TWFE": res2,
    "(3) TWFE+H2": res3,
}

# ── Build regression table ────────────────────────────────────────────────────
row_order = [
    "rd_intensity",
    "firm_size",
    "rd_x_size",
    "leverage",
    "Firm FE",
    "Year FE",
    "Clustered SE",
    "N",
    "R²",
]

results_df = pd.DataFrame(index=row_order, columns=models.keys())

for label, res in models.items():
    for var in ["rd_intensity", "firm_size", "rd_x_size", "leverage"]:
        results_df.loc[var, label] = format_coef(res, var)

    results_df.loc["Firm FE", label] = "No" if label == "(1) OLS" else "Yes"
    results_df.loc["Year FE", label] = "No" if label == "(1) OLS" else "Yes"
    results_df.loc["Clustered SE", label] = "No" if label == "(1) OLS" else "Yes"
    results_df.loc["N", label] = f"{int(res.nobs):,}"
    results_df.loc["R²", label] = f"{res.rsquared:.3f}"

results_df = results_df.fillna("")

print("\n=== Regression Results ===")
print(results_df.to_string())

results_df.to_csv(TABLE_PATH / "regression_results.csv")
print("\nSaved regression_results.csv")

# ── Diagnostics ───────────────────────────────────────────────────────────────
print("\n--- H1 Diagnostic ---")
if "rd_intensity" in res2.params.index:
    b_rd = res2.params["rd_intensity"]
    p_rd = res2.pvalues["rd_intensity"]
    stars = stars_from_pvalue(p_rd) or "(n.s.)"
    print(f"  β(R&D intensity) = {b_rd:.3f} {stars}  (p = {p_rd:.3f})")

    if b_rd < 0 and p_rd < 0.10:
        print("  → H1 supported: R&D intensity is negatively related to current-period ROA.")
    else:
        print("  → H1 not supported at conventional significance levels.")

print("\n--- H2 Diagnostic ---")
if "rd_x_size" in res3.params.index:
    b_int = res3.params["rd_x_size"]
    p_int = res3.pvalues["rd_x_size"]
    stars = stars_from_pvalue(p_int) or "(n.s.)"
    print(f"  β(R&D intensity × firm size) = {b_int:.3f} {stars}  (p = {p_int:.3f})")

    if b_int > 0 and p_int < 0.10:
        print("  → H2 supported: larger firms experience a weaker negative R&D-performance relationship.")
    else:
        print("  → H2 not supported at conventional significance levels.")

print(
    """
─────────────────────────────────────────────────────────────
Interpretation guide:
  Stars: *** p<0.01, ** p<0.05, * p<0.10
  SEs in parentheses
  Model (1): pooled OLS with robust SEs
  Models (2)–(3): firm FE + year FE with firm-clustered SEs
─────────────────────────────────────────────────────────────
"""
)
