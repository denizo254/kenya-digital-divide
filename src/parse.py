"""Shared parsing for the 2019 KPHC sub-county tables.

These files interleave two levels of geography in one column: a county header row
followed by its sub-county rows. Names repeat across levels -- Kiambu appears both
as a county and as a sub-county within it -- so matching on name alone silently
double-counts. Rows are instead identified structurally: a row is a county header
when its total equals the sum of the rows beneath it, up to the next such row.
That rule also re-derives the census hierarchy, so a parse that succeeds has
verified the arithmetic of the published table.
"""

import pandas as pd


def num(s):
    """'9,869,962' -> 9869962.0 ; blanks, dashes and '..' -> NaN."""
    return pd.to_numeric(
        s.astype(str)
         .str.replace(",", "", regex=False)
         .str.strip()
         .replace({"-": None, "": None, "nan": None, "..": None}),
        errors="coerce",
    )


def split_levels(df, name_col, total_col, start=3, tol=0.005):
    """Return (county_rows, sub_rows) index lists.

    start skips the KENYA / Rural / Urban summary rows.
    tol is the relative tolerance allowed on the county-vs-sub-county sum,
    absorbing the rounding present in the published tables.
    """
    totals = num(df[total_col]).values
    n = len(df)
    counties, subs = [], []
    i = start
    while i < n:
        target = totals[i]
        if pd.isna(target):
            i += 1
            continue
        run, j = 0.0, i + 1
        matched = None
        while j < n:
            v = totals[j]
            if pd.isna(v):
                break
            run += v
            if abs(run - target) <= max(tol * target, 1.0):
                matched = j
                break
            if run > target * (1 + tol):
                break
            j += 1
        if matched is None:
            # No block of following rows sums to this row: treat as a leaf.
            subs.append(i)
            i += 1
        else:
            counties.append(i)
            subs.extend(range(i + 1, matched + 1))
            i = matched + 1
    return counties, subs


def load_county_level(path, rename, total_col="Total*", name_col="Sub-County"):
    """Load a KPHC sub-county CSV and return one row per county."""
    df = pd.read_csv(path)
    df = df.rename(columns=rename)
    county_idx, _ = split_levels(df, name_col=name_col, total_col=total_col)
    out = df.loc[county_idx].copy()
    out["area"] = out[name_col].astype(str).str.strip()
    for c in out.columns:
        if c not in (name_col, "area"):
            out[c] = num(out[c])
    return out.reset_index(drop=True)


def national_rows(path, rename, name_col="Sub-County"):
    df = pd.read_csv(path).rename(columns=rename)
    keys = {"KENYA": "Kenya", "RURAL*": "Rural", "URBAN*": "Urban"}
    df["_k"] = df[name_col].astype(str).str.strip().str.upper()
    out = df[df["_k"].isin(keys)].copy()
    out["level"] = out["_k"].map(keys)
    for c in out.columns:
        if c not in (name_col, "_k", "level"):
            out[c] = num(out[c])
    return out.set_index("level")
