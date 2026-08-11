"""Fact-check: assert every figure quoted in article.md against the cleaned data.

Any claim that drifts from the source fails loudly here rather than quietly in print.
Run after 02_analyse.py.
"""

import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"

c = pd.read_csv(CLEAN / "counties_digital.csv")
nat = pd.read_csv(CLEAN / "national.csv", index_col=0)
K = nat.loc["Kenya"]

checks, failures = [], []


def claim(text, got, want, tol=0.051):
    ok = abs(got - want) <= tol
    checks.append((ok, text, got, want))
    if not ok:
        failures.append(text)


# --- headline gender figures ---------------------------------------------
claim("men phone ownership 47.6%", K.phone_m, 47.6)
claim("women phone ownership 47.0%", K.phone_f, 47.0)
claim("phone gender gap 0.6 pts", K.phone_gap, 0.6)
claim("men internet use 25.1%", K.net_m, 25.1)
claim("women internet use 20.1%", K.net_f, 20.1)
claim("internet gender gap 5.0 pts", K.net_gap, 5.0)
claim("internet gap > 8x phone gap", K.net_gap / K.phone_gap, 8.33, tol=0.05)

# --- the nineteen counties -----------------------------------------------
w = c[c.phone_gap < 0]
claim("19 counties where women out-own men on phones", len(w), 19, tol=0)
claim("...in all 19, men still lead on internet", int((w.net_gap > 0).sum()), 19, tol=0)

vih = c[c.area == "VIHIGA"].iloc[0]
claim("Vihiga female phone lead 4.8 pts", -vih.phone_gap, 4.8)
claim("Vihiga internet gap 3.3 pts", vih.net_gap, 3.3)
claim("Vihiga is the widest female phone lead", -vih.phone_gap, -c.phone_gap.min())

kis = c[c.area == "KISUMU"].iloc[0]
claim("Kisumu phone gap within 0.1 pt", abs(kis.phone_gap), 0.1)
claim("Kisumu internet gap 6.4 pts", kis.net_gap, 6.4)

# --- geography ------------------------------------------------------------
nbo = c[c.area == "NAIROBI CITY"].iloc[0]
tur = c[c.area == "TURKANA"].iloc[0]
claim("Nairobi internet use 52.4%", nbo.net_pct, 52.4)
claim("Turkana internet use 6.9%", tur.net_pct, 6.9)
claim("Nairobi:Turkana ratio > 7x", nbo.net_pct / tur.net_pct, 7.59, tol=0.05)
claim("national internet use 22.6%", K.net_pct, 22.6)
claim("11 counties above the national rate", int((c.net_pct > K.net_pct).sum()), 11, tol=0)

below = c[c.net_pct < K.net_pct]
share = 100 * below.population.sum() / c.population.sum()
claim("~64% live in counties below the national rate", share, 63.7, tol=0.5)
claim("county populations reconcile to census total",
      c.population.sum(), 47_564_296, tol=1)

# --- urban / rural --------------------------------------------------------
claim("urban phone 62.6%", nat.loc["Urban", "phone_pct"], 62.6)
claim("rural phone 40.5%", nat.loc["Rural", "phone_pct"], 40.5)
claim("urban:rural phone 1.6x",
      nat.loc["Urban", "phone_pct"] / nat.loc["Rural", "phone_pct"], 1.55, tol=0.02)
claim("urban internet 42.5%", nat.loc["Urban", "net_pct"], 42.5)
claim("rural internet 13.7%", nat.loc["Rural", "net_pct"], 13.7)
claim("urban:rural internet 3.1x",
      nat.loc["Urban", "net_pct"] / nat.loc["Rural", "net_pct"], 3.10, tol=0.02)

# --- conversion -----------------------------------------------------------
claim("phone vs internet correlation r = 0.87", c.ph_pct.corr(c.net_pct), 0.874, tol=0.005)
claim("Nairobi conversion 76%", 100 * nbo.conversion, 75.8, tol=0.5)
tana = c[c.area == "TANA RIVER"].iloc[0]
claim("Tana River conversion 28%", 100 * tana.conversion, 28.2, tol=0.5)
claim("conversion spread nearly 3x", nbo.conversion / tana.conversion, 2.69, tol=0.05)

# --- report ---------------------------------------------------------------
width = max(len(t) for _, t, _, _ in checks)
for ok, text, got, want in checks:
    print(f"[{'OK ' if ok else 'FAIL'}] {text:<{width}}  got {got:>12,.3f}  expected {want:,.3f}")

print(f"\n{sum(1 for ok, *_ in checks if ok)}/{len(checks)} claims verified")
if failures:
    raise SystemExit("FAILED CLAIMS:\n  " + "\n  ".join(failures))
print("All figures in article.md match the source data.")
