import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def create_messy_survey(n_rows=1000, seed=42, filename="raw_field_survey.csv"):
    rng = np.random.default_rng(seed)

    # 1. Generate base clean records
    unique_ids = [f"SURV-{20260000 + i}" for i in range(1, n_rows + 1)]
    base_date = datetime(2026, 1, 1)
    dates = [base_date + timedelta(days=int(x)) for x in rng.integers(0, 180, size=n_rows)]

    clean_collectors = [
        "Grace Wanjiku",
        "David Ochieng",
        "Faith Chepkoech",
        "Samuel Ng'ang'a",
        "Brian Kiprop",
        "Mary Atieno",
        "Peter Kamau",
        "Sarah O'Connor",
        "Kevin Mutua",
        "Mercy Nekesa",
    ]
    collectors = rng.choice(clean_collectors, size=n_rows)

    regions = rng.choice(
        ["Eastern Mau", "Rift Valley", "Nyanza", "Western", "Central Highlands"],
        size=n_rows,
        p=[0.30, 0.25, 0.20, 0.15, 0.10],
    )

    site_types = rng.choice(
        ["Forest Edge", "Agroforestry", "Deep Forest", "Wetland Buffer"],
        size=n_rows,
        p=[0.35, 0.30, 0.20, 0.15],
    )

    # Realistic physiological & physicochemical distributions
    sample_weights = rng.normal(loc=250.0, scale=55.0, size=n_rows).round(1)
    moisture_pct = rng.normal(loc=17.8, scale=1.9, size=n_rows).round(2)
    ph_level = rng.normal(loc=4.1, scale=0.45, size=n_rows).round(2)
    hmf_mg_kg = rng.gamma(shape=2.5, scale=8.0, size=n_rows).round(1)
    satisfaction = rng.choice([1, 2, 3, 4, 5], size=n_rows, p=[0.05, 0.10, 0.20, 0.40, 0.25])

    df = pd.DataFrame({
        "respondent_id": unique_ids,
        "collection_date": [d.strftime("%Y-%m-%d") for d in dates],
        "collector_name": collectors,
        "region": regions,
        "site_type": site_types,
        "sample_weight_g": sample_weights.astype(str),
        "moisture_pct": moisture_pct,
        "ph_level": ph_level,
        "hmf_mg_kg": hmf_mg_kg.astype(str),
        "satisfaction_score": satisfaction.astype(float),
    })

    # 2. Inject realistic messy anomalies
    # A. Inconsistent collector name casing & extra whitespace (~25% of rows)
    for idx in rng.choice(n_rows, size=int(n_rows * 0.25), replace=False):
        name = df.at[idx, "collector_name"]
        messy_style = rng.choice([
            name.lower(),
            name.upper(),
            f"  {name.lower()} ",
            name.replace(" ", "   ").lower(),
            name.swapcase(),
        ])
        df.at[idx, "collector_name"] = messy_style

    # B. Inconsistent region & site type casing, whitespace, and typos
    region_typos = {
        "Eastern Mau": [" eastern mau ", "EASTERN MAU", "E. Mau", "Eastern-Mau"],
        "Rift Valley": ["rift valley ", "RIFT VALLEY", "RiftValley", "Rift valley"],
        "Nyanza": ["nyanza", " NYANZA ", "Nyanza Region"],
        "Western": ["western ", "WESTERN", "Westrn"],
        "Central Highlands": ["central highlands", "CENTRAL HIGHLANDS", "Central"],
    }
    for idx in rng.choice(n_rows, size=int(n_rows * 0.18), replace=False):
        orig = df.at[idx, "region"]
        df.at[idx, "region"] = rng.choice(region_typos[orig])

    site_typos = {
        "Forest Edge": ["forest edge", " FOREST EDGE ", "Forest-Edge"],
        "Agroforestry": ["agro-forestry", "AGROFORESTRY", "agroforestry "],
        "Deep Forest": ["deep forest", "DEEP FOREST", "Deep_Forest"],
        "Wetland Buffer": ["wetland buffer", "WETLAND BUFFER", "Wetland"],
    }
    for idx in rng.choice(n_rows, size=int(n_rows * 0.15), replace=False):
        orig = df.at[idx, "site_type"]
        df.at[idx, "site_type"] = rng.choice(site_typos[orig])

    # C. Mixed date formats (~20% of rows)
    for idx in rng.choice(n_rows, size=int(n_rows * 0.20), replace=False):
        dt = datetime.strptime(df.at[idx, "collection_date"], "%Y-%m-%d")
        fmt = rng.choice(["%m/%d/%Y", "%Y/%m/%d", "%d-%b-%Y"])
        df.at[idx, "collection_date"] = dt.strftime(fmt)

    # D. Embedded units & string nulls in numeric columns
    for idx in rng.choice(n_rows, size=int(n_rows * 0.12), replace=False):
        df.at[idx, "sample_weight_g"] = f"{df.at[idx, 'sample_weight_g']}g"
    for idx in rng.choice(n_rows, size=int(n_rows * 0.08), replace=False):
        df.at[idx, "hmf_mg_kg"] = f"{df.at[idx, 'hmf_mg_kg']} mg/kg"

    for idx in rng.choice(n_rows, size=int(n_rows * 0.04), replace=False):
        df.at[idx, "sample_weight_g"] = rng.choice(["N/A", "missing", ""])
    for idx in rng.choice(n_rows, size=int(n_rows * 0.04), replace=False):
        df.at[idx, "hmf_mg_kg"] = rng.choice(["ND", "null", "N/A"])

    # E. Physically impossible outliers & missing values
    for idx in rng.choice(n_rows, size=15, replace=False):
        df.at[idx, "sample_weight_g"] = str(rng.choice([-50.0, -12.5, 9999.0]))

    for idx in rng.choice(n_rows, size=12, replace=False):
        df.at[idx, "moisture_pct"] = rng.choice([-4.2, 104.5, 118.0])
    df.loc[rng.choice(n_rows, size=25, replace=False), "moisture_pct"] = np.nan

    for idx in rng.choice(n_rows, size=10, replace=False):
        df.at[idx, "ph_level"] = rng.choice([-1.5, 16.2, 41.0])
    df.loc[rng.choice(n_rows, size=20, replace=False), "ph_level"] = np.nan

    for idx in rng.choice(n_rows, size=14, replace=False):
        df.at[idx, "satisfaction_score"] = rng.choice([0, 6, 99])
    df.loc[rng.choice(n_rows, size=30, replace=False), "satisfaction_score"] = np.nan

    # F. Duplicate records (35 exact duplicates + 25 updated re-submissions)
    exact_dups = df.sample(n=35, random_state=seed)
    updated_dups = df.sample(n=25, random_state=seed + 1).copy()
    updated_dups["satisfaction_score"] = 5.0
    updated_dups["sample_weight_g"] = "265.0"

    messy_df = pd.concat([df, exact_dups, updated_dups], ignore_index=True)
    messy_df = messy_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    messy_df.to_csv(filename, index=False)
    print(f"Generated {filename}: {len(messy_df)} total rows ({n_rows} unique IDs + 60 duplicates).")


if __name__ == "__main__":
    create_messy_survey()
