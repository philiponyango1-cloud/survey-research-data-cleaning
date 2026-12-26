# Field Survey & Physicochemical Sample Data Cleaning Pipeline (Python)

![Data Cleaning Audit & Regional Quality Chart](cleaning_audit_chart.png)

## 1. Business & Research Problem
Field questionnaires and laboratory sample logs collected across multiple ecological regions frequently arrive with structural inconsistencies: duplicate respondent submissions, unstandardized collector names, regional spelling variants, mixed date formats, embedded measurement units (`"210.0g"`, `"18.5 mg/kg"`), and physically impossible sensor/entry errors (negative weights, moisture `> 100%`, or out-of-range Likert scores). Left uncleaned, these anomalies distort regional quality benchmarks and cause automated reporting scripts to fail.

To protect participant confidentiality while benchmarking production ETL logic, `generate_messy_survey.py` simulates **1,060 anonymized field records** (`1,000` unique samples + `60` duplicate entries) across five Kenyan ecological zones, and `clean_survey_pipeline.py` transforms them into a validated, analysis-ready dataset (`cleaned_field_survey.csv`).

---

## 2. Core Data Cleaning Objectives & Rules Applied

| Cleaning Objective | Issue Identified in `raw_field_survey.csv` | Python (`pandas`) Transformation Rule |
|---|---|---|
| **Uniqueness** | 35 exact duplicate rows + 25 updated re-submissions (`1,060` total rows) | Removed exact duplicates and retained the latest submission per `respondent_id` (`keep="last"`), yielding **1,000 verified records**. |
| **Consistency (Names)** | Mixed casing, extra leading/trailing spaces, and double spaces (`"  grace   wanjiku "`, `"GRACE WANJIKU"`) | Trimmed whitespace, collapsed multiple spaces via regex (`\s+`), and applied **Title Case** (`"Grace Wanjiku"`), consolidating variants into **10 canonical collectors**. |
| **Consistency (Categories)** | Spelling and casing variants (`" eastern mau "`, `"E. Mau"`, `"agro-forestry"`) | Normalized casing/whitespace and mapped abbreviations to **5 standard regions** and **4 standard site types**. |
| **Uniformity (Dates & Units)** | 4 mixed date formats (`MM/DD/YYYY`, `YYYY/MM/DD`, `DD-Mon-YYYY`) and embedded text units (`g`, `mg/kg`, `N/A`) | Parsed all dates to ISO `YYYY-MM-DD` and stripped non-numeric characters before casting to numeric types. |
| **Accuracy & Completeness** | Negative weights, weights `> 2,000g`, moisture `> 100%`, invalid pH, Likert scores outside `1–5`, and missing nulls | Flagged out-of-bounds physical values as `NaN` and median-imputed missing entries so skewed outliers do not bias averages. |
| **Feature Engineering** | Raw moisture and HMF values lacked an export-readiness classification | Derived `quality_grade` (`Grade A (Export Standard)` where `moisture_pct <= 20.0%` and `hmf_mg_kg <= 40.0 mg/kg`). |

---

## 3. Post-Cleaning Analytical Insights
* **100% Data Integrity Verified:** Automated `assert` checks confirm zero duplicate IDs, zero null values, standardized categorical domains, and valid physiological bounds across all **1,000 unique records**.
* **Export-Grade Quality Distribution:** Deriving the `quality_grade` indicator separates premium **Grade A (Export Standard)** samples from standard batches, enabling regional quality managers to target post-harvest moisture and storage interventions where HMF or moisture exceeds thresholds.
* **Automated CI/CD Reproducibility:** Configured with **GitHub Actions** (`.github/workflows/run_pipeline.yml`) so every update to the pipeline automatically regenerates, validates, and commits the cleaned dataset and visual audit chart.

---

## 4. Repository Structure & How to Run

```text
survey-research-data-cleaning/
├── .github/workflows/run_pipeline.yml  # Automated CI/CD pipeline execution
├── generate_messy_survey.py            # Reproducible 1,060-row messy dataset simulation
├── clean_survey_pipeline.py            # Modular cleaning, validation, and charting script
├── raw_field_survey.csv                # Raw input dataset (1,060 rows)
├── cleaned_field_survey.csv            # Verified analysis-ready output (1,000 rows)
├── cleaning_audit_chart.png            # Before-and-after standardization & regional chart
├── requirements.txt                    # Python dependencies (pandas, numpy, matplotlib)
└── README.md                           # Project documentation and insights
```

```bash
pip install -r requirements.txt
python generate_messy_survey.py
python clean_survey_pipeline.py
```
