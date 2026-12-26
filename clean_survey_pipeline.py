import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def run_cleaning_pipeline(
    input_file="raw_field_survey.csv",
    output_file="cleaned_field_survey.csv",
    chart_file="cleaning_audit_chart.png",
):
    raw_df = pd.read_csv(input_file)
    initial_rows = len(raw_df)
    raw_unique_collectors = raw_df["collector_name"].nunique()
    raw_unique_regions = raw_df["region"].nunique()
    raw_unique_sites = raw_df["site_type"].nunique()

    print("==========================================")
    print("  SURVEY & RESEARCH DATA CLEANING AUDIT   ")
    print("==========================================")
    print(f"Initial raw rows:            {initial_rows}")

    # 1. Deduplication
    df = raw_df.drop_duplicates()
    df = df.drop_duplicates(subset=["respondent_id"], keep="last").copy()
    duplicates_removed = initial_rows - len(df)
    print(f"Duplicates removed:          {duplicates_removed}")
    print(f"Verified unique records:     {len(df)}")

    # 2. Standardize Collector Names (Trim, Collapse Spaces, Title Case)
    df["collector_name"] = (
        df["collector_name"]
        .astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.title()
    )

    # 3. Standardize Region & Site Type Categories
    region_map = {
        "eastern mau": "Eastern Mau",
        "e. mau": "Eastern Mau",
        "eastern-mau": "Eastern Mau",
        "rift valley": "Rift Valley",
        "riftvalley": "Rift Valley",
        "nyanza": "Nyanza",
        "nyanza region": "Nyanza",
        "western": "Western",
        "westrn": "Western",
        "central highlands": "Central Highlands",
        "central": "Central Highlands",
    }
    df["region"] = (
        df["region"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace(region_map)
    )

    site_map = {
        "forest edge": "Forest Edge",
        "forest-edge": "Forest Edge",
        "agroforestry": "Agroforestry",
        "agro-forestry": "Agroforestry",
        "deep forest": "Deep Forest",
        "deep_forest": "Deep Forest",
        "wetland buffer": "Wetland Buffer",
        "wetland": "Wetland Buffer",
    }
    df["site_type"] = (
        df["site_type"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace(site_map)
    )

    # 4. Parse Mixed Date Formats to ISO YYYY-MM-DD
    df["collection_date"] = pd.to_datetime(
        df["collection_date"], format="mixed", dayfirst=False
    ).dt.strftime("%Y-%m-%d")

    # 5. Strip Embedded Units & Parse Numeric Fields
    for col in ["sample_weight_g", "hmf_mg_kg"]:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(r"[^0-9.-]", "", regex=True)
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 6. Filter Impossible Physical Outliers & Median-Impute Missing Values
    df.loc[(df["sample_weight_g"] < 10) | (df["sample_weight_g"] > 2000), "sample_weight_g"] = np.nan
    df["sample_weight_g"] = df["sample_weight_g"].fillna(df["sample_weight_g"].median()).round(1)

    df.loc[(df["moisture_pct"] < 0) | (df["moisture_pct"] > 100), "moisture_pct"] = np.nan
    df["moisture_pct"] = df["moisture_pct"].fillna(df["moisture_pct"].median()).round(2)

    df.loc[(df["ph_level"] < 2.0) | (df["ph_level"] > 9.0), "ph_level"] = np.nan
    df["ph_level"] = df["ph_level"].fillna(df["ph_level"].median()).round(2)

    df.loc[df["hmf_mg_kg"] < 0, "hmf_mg_kg"] = np.nan
    df["hmf_mg_kg"] = df["hmf_mg_kg"].fillna(df["hmf_mg_kg"].median()).round(1)

    df.loc[(df["satisfaction_score"] < 1) | (df["satisfaction_score"] > 5), "satisfaction_score"] = np.nan
    df["satisfaction_score"] = df["satisfaction_score"].fillna(df["satisfaction_score"].median()).astype(int)

    # 7. Derived Feature Engineering (Export Quality Classification)
    df["quality_grade"] = np.where(
        (df["moisture_pct"] <= 20.0) & (df["hmf_mg_kg"] <= 40.0),
        "Grade A (Export Standard)",
        "Grade B (Standard)",
    )

    # 8. Automated Quality Assertions
    assert df["respondent_id"].is_unique, "Duplicate respondent IDs remain!"
    assert df["collector_name"].nunique() == 10, f"Unexpected collector count: {df['collector_name'].nunique()}"
    assert df["region"].isin(["Eastern Mau", "Rift Valley", "Nyanza", "Western", "Central Highlands"]).all()
    assert df["site_type"].isin(["Forest Edge", "Agroforestry", "Deep Forest", "Wetland Buffer"]).all()
    assert df["sample_weight_g"].between(10, 2000).all()
    assert df["moisture_pct"].between(0, 100).all()
    assert df["ph_level"].between(2.0, 9.0).all()
    assert df["satisfaction_score"].between(1, 5).all()
    assert df.isna().sum().sum() == 0, "Null values remain!"

    # 9. Export Cleaned CSV
    df.to_csv(output_file, index=False)

    # 10. Print Summary Metrics & Regional Insights for Documentation
    print("\n--- BEFORE vs. AFTER STANDARDIZATION ---")
    print(f"Collector name labels: {raw_unique_collectors} -> {df['collector_name'].nunique()}")
    print(f"Region labels:         {raw_unique_regions} -> {df['region'].nunique()}")
    print(f"Site type labels:      {raw_unique_sites} -> {df['site_type'].nunique()}")

    print("\n--- POST-CLEANING REGIONAL INSIGHTS ---")
    summary = (
        df.groupby("region")
        .agg(
            samples=("respondent_id", "count"),
            avg_moisture=("moisture_pct", "mean"),
            avg_hmf=("hmf_mg_kg", "mean"),
            grade_a_pct=("quality_grade", lambda s: (s == "Grade A (Export Standard)").mean() * 100),
        )
        .round(2)
        .sort_values("grade_a_pct", ascending=False)
    )
    print(summary.to_string())

    # 11. Generate Before vs. After Visual Audit Chart
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

    # Left panel: Categorical Label Consolidation
    categories = ["Collectors", "Regions", "Site Types"]
    before_counts = [raw_unique_collectors, raw_unique_regions, raw_unique_sites]
    after_counts = [
        df["collector_name"].nunique(),
        df["region"].nunique(),
        df["site_type"].nunique(),
    ]
    x = np.arange(len(categories))
    width = 0.35
    axes[0].bar(x - width / 2, before_counts, width, label="Raw (Messy)", color="#d9534f")
    axes[0].bar(x + width / 2, after_counts, width, label="Cleaned (Standard)", color="#2e7d32")
    axes[0].set_title("Categorical Label Standardization")
    axes[0].set_ylabel("Unique Text Variants")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(categories)
    axes[0].legend()

    # Right panel: Grade A Export Quality Share by Region
    regions_sorted = summary.index.tolist()
    grade_a_vals = summary["grade_a_pct"].tolist()
    axes[1].barh(regions_sorted[::-1], grade_a_vals[::-1], color="#1565c0")
    axes[1].set_title("Grade A Export Quality Share by Region (%)")
    axes[1].set_xlabel("Grade A Samples (%)")
    axes[1].set_xlim(0, 100)

    plt.tight_layout()
    plt.savefig(chart_file, dpi=150)
    plt.close()
    print(f"\nSaved cleaned data to {output_file} and audit chart to {chart_file}.")


if __name__ == "__main__":
    run_cleaning_pipeline()
