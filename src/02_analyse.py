"""Analysis: phone ownership vs internet use, by sex and county, 2019 KPHC.

Reads only from data/raw/ (untouched downloads), writes tidy tables to data/clean/,
and prints every figure quoted in the article so each can be checked against source.

Source: 2019 Kenya Population and Housing Census, Volume IV (KNBS), via openAFRICA.
Licence: Creative Commons Attribution.
"""

import pathlib

import pandas as pd

from parse import load_county_level, national_rows, num

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)
pd.set_option("display.width", 200)

NET_COLS = {
    "Total*": "net_n", "per cent": "net_pct",
    "Male": "net_m_n", "per cent.1": "net_m_pct",
    "Female": "net_f_n", "per cent.2": "net_f_pct",
}
PH_COLS = {
    "Total*.1": "ph_n", "per cent": "ph_pct",
    "Male.1": "ph_m_n", "per cent.1": "ph_m_pct",
    "Female.1": "ph_f_n", "per cent.2": "ph_f_pct",
}

net = load_county_level(RAW / "internet_use.csv", NET_COLS, total_col="net_n")
ph = load_county_level(RAW / "mobile_phone.csv", PH_COLS, total_col="ph_n")
net_nat = national_rows(RAW / "internet_use.csv", NET_COLS)
ph_nat = national_rows(RAW / "mobile_phone.csv", PH_COLS)

assert len(net) == 47 and len(ph) == 47, "expected 47 counties in each table"

# ------------------------------------------------------------------ national
print("=" * 80)
print("NATIONAL AND RESIDENCE FIGURES  (population aged 3+)")
print("=" * 80)
rows = []
for lvl in ["Kenya", "Rural", "Urban"]:
    n, p = net_nat.loc[lvl], ph_nat.loc[lvl]
    rows.append(dict(level=lvl,
                     phone_pct=p["ph_pct"], phone_m=p["ph_m_pct"], phone_f=p["ph_f_pct"],
                     phone_gap=p["ph_m_pct"] - p["ph_f_pct"],
                     net_pct=n["net_pct"], net_m=n["net_m_pct"], net_f=n["net_f_pct"],
                     net_gap=n["net_m_pct"] - n["net_f_pct"]))
nat = pd.DataFrame(rows).set_index("level")
for lvl, r in nat.iterrows():
    print(f"{lvl:6s} phone {r.phone_pct:5.1f}%  (M {r.phone_m:4.1f} / F {r.phone_f:4.1f}  gap {r.phone_gap:+.1f})"
          f"   internet {r.net_pct:5.1f}%  (M {r.net_m:4.1f} / F {r.net_f:4.1f}  gap {r.net_gap:+.1f})")

K = nat.loc["Kenya"]
print(f"\nurban:rural ratio   phone {nat.loc['Urban','phone_pct']/nat.loc['Rural','phone_pct']:.2f}x"
      f"    internet {nat.loc['Urban','net_pct']/nat.loc['Rural','net_pct']:.2f}x")

# ------------------------------------------------------------------ counties
c = net[["area", "net_pct", "net_m_pct", "net_f_pct", "net_n"]].merge(
    ph[["area", "ph_pct", "ph_m_pct", "ph_f_pct"]], on="area", how="inner")
assert len(c) == 47, f"county merge produced {len(c)} rows"

pop = pd.read_csv(RAW / "population_by_county.csv", skiprows=5)
pop.columns = ["name", "population", "land_area", "density"]
pop = pop.dropna(subset=["name"])
pop = pop[~pop["name"].isin(["name", "Kenya"])].copy()
pop["population"] = num(pop["population"])
pop["k"] = pop["name"].str.upper().str.replace(r"[^A-Z]", "", regex=True)
c["k"] = (c["area"].str.upper()
          .str.replace("NAIROBI CITY", "NAIROBI", regex=False)
          .str.replace(r"[^A-Z]", "", regex=True))
c = c.merge(pop[["k", "population"]], on="k", how="left")
assert c["population"].notna().all(), f"unmatched: {c[c.population.isna()].area.tolist()}"

c["phone_gap"] = c["ph_m_pct"] - c["ph_f_pct"]
c["net_gap"] = c["net_m_pct"] - c["net_f_pct"]
c["gap_excess"] = c["net_gap"] - c["phone_gap"]
c["conversion"] = c["net_pct"] / c["ph_pct"]
c = c.sort_values("net_pct", ascending=False).reset_index(drop=True)
c.drop(columns=["k"]).to_csv(CLEAN / "counties_digital.csv", index=False)
nat.to_csv(CLEAN / "national.csv")

# ------------------------------------------------------------------ findings
print("\n" + "=" * 80)
print("FINDING 1 - phones are owned near-equally by sex; the internet is not used equally")
print("=" * 80)
print(f"  national phone gender gap    : {K.phone_gap:+.1f} pts  (M {K.phone_m}, F {K.phone_f})")
print(f"  national internet gender gap : {K.net_gap:+.1f} pts  (M {K.net_m}, F {K.net_f})")
print(f"  the internet gap is {K.net_gap / K.phone_gap:.1f}x the phone gap")
print(f"  counties where internet gap > phone gap : {int((c.gap_excess > 0).sum())}/47")
print(f"  counties where phone gap is negative (women own more) : "
      f"{int((c.phone_gap < 0).sum())}/47")
print(f"  ...of those, how many still show a positive internet gap: "
      f"{int(((c.phone_gap < 0) & (c.net_gap > 0)).sum())}")
print("\n  widest internet gender gaps:")
print(c.nlargest(5, 'net_gap')[['area', 'ph_pct', 'phone_gap', 'net_pct', 'net_gap']].to_string(index=False))

print("\n" + "=" * 80)
print("FINDING 2 - the county spread")
print("=" * 80)
print(c.head(5)[["area", "net_pct", "ph_pct"]].to_string(index=False))
print("  ...")
print(c.tail(5)[["area", "net_pct", "ph_pct"]].to_string(index=False))
hi, lo = c.iloc[0], c.iloc[-1]
print(f"\n  {hi.area} {hi.net_pct}%  vs  {lo.area} {lo.net_pct}%  -> {hi.net_pct/lo.net_pct:.1f}x")
print(f"  national rate {K.net_pct}% ; counties above it: {int((c.net_pct > K.net_pct).sum())}/47")
below = c[c.net_pct < K.net_pct]
print(f"  people in counties below the national rate: {below.population.sum():,.0f}"
      f" of {c.population.sum():,.0f} ({100*below.population.sum()/c.population.sum():.0f}%)")

print("\n" + "=" * 80)
print("FINDING 3 - owning a phone does not convert to internet use evenly")
print("=" * 80)
print(f"  Pearson r (phone% vs internet%), 47 counties: {c.ph_pct.corr(c.net_pct):.3f}")
print(f"  conversion ratio range: {c.conversion.min():.2f} ({c.loc[c.conversion.idxmin(),'area']})"
      f" to {c.conversion.max():.2f} ({c.loc[c.conversion.idxmax(),'area']})")
print("\n  lowest conversion (phones widely held, internet use rare):")
print(c.nsmallest(5, "conversion")[["area", "ph_pct", "net_pct", "conversion"]].to_string(index=False))
print("\n  highest conversion:")
print(c.nlargest(5, "conversion")[["area", "ph_pct", "net_pct", "conversion"]].to_string(index=False))

print(f"\nwrote {CLEAN/'counties_digital.csv'}  and  {CLEAN/'national.csv'}")
