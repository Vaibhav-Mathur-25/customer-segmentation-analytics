# Customer Segmentation & Sales Analytics

An end-to-end data science project that segments e-commerce customers using **RFM analysis** (Recency, Frequency, Monetary — a standard framework for scoring customers based on how recently, how often, and how much they buy) combined with K-Means clustering. Built on ~1M transactions from the UCI Online Retail II dataset, using MySQL for data cleaning and feature extraction, Python (pandas, scikit-learn) for clustering, and Power BI for an interactive dashboard.

**Key finding**: a small "Champions" segment generates the large majority of total revenue despite being one of the smaller customer groups by headcount, while a "Lost & Net-Negative" segment shows negative net value due to return volume outweighing purchases — suggesting retention effort is best focused on recent, frequent buyers rather than spread evenly across the customer base.

## Tech stack

- **MySQL** — data loading, cleaning, RFM feature extraction (SQL)
- **Python** (pandas, SQLAlchemy, scikit-learn, matplotlib) — preprocessing, K-Means clustering, cluster validation
- **Power BI** — interactive dashboard connecting live to MySQL and to clustering output

## Dataset

[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) — ~1,067,371 e-commerce transactions from a UK-based online gift retailer, spanning December 2009 to December 2011.

## Pipeline

### 1. Data loading (`load_data.py`)
Reads both sheets of the source Excel file (`Year 2009-2010`, `Year 2010-2011`), verifies column consistency between them, combines into a single table, and loads it into MySQL as `online_retail_raw` (1,067,371 rows).

### 2. Data cleaning (`data_cleaning.sql`)
Creates `online_retail_clean` from the raw table, applying two filters:

| Filter | Rows removed | Reasoning |
|---|---|---|
| `Customer ID IS NULL` | 243,007 (22.8%) | RFM is a per-customer metric; transactions with no known customer can't be attributed to anyone |
| `Price <= 0` | 6,207 (0.6%) | Inspection of the `Description` field showed these are mostly internal stock/accounting entries (`damaged`, `check`, `Adjustment`, `NULL`), not real customer purchases |

**Deliberately kept**: negative `Quantity` (returns/cancellations, ~2.1% of rows) — included so Monetary reflects each customer's *net* value to the business, not just gross spend. Also kept apparent row-level duplicates after confirming via manual inspection of the source Excel file that they exist in the original data (not a loading artifact) and don't distort Frequency (counted as distinct invoices) or Monetary (sum is invariant to row-splitting).

Result: 824,293 clean rows.

### 3. RFM extraction (`rfm_extraction.sql`, run via `extract_rfm.py`)
Computes, per customer (5,939 unique customers):
- **Recency** — days since last purchase, relative to a fixed reference date (2011-12-10, one day after the last transaction in the dataset)
- **Frequency** — count of distinct invoices
- **Monetary** — net spend (`SUM(Quantity × Price)`, including returns)

Exported to `rfm_clustered.csv` after clustering (see below).

### 4. Clustering (`clustering.ipynb`)
- **Preprocessing**: Frequency and Monetary are heavily right-skewed (mean/median comparison confirmed this isn't just a few outliers but skew across the whole distribution), so both were log-transformed (`log1p` for Frequency; a signed log transform for Monetary, since it can be negative for net-returners). Recency was left untransformed and only scaled, since its large-value differences (e.g. 100 vs. 400 days inactive) are behaviorally meaningful and log transform would flatten that signal.
- **Scaling**: `StandardScaler` applied to all three features so no single feature dominates K-Means' distance calculations due to scale alone.
- **Choosing k**: evaluated via the elbow method (inertia vs. k) and confirmed independently with silhouette score, which peaked at **k = 4** (0.424) — agreement between both methods, not just a visual guess.
- **Segments** (named from cluster-average RFM values, not arbitrary labels):

| Segment | Recency | Frequency | Monetary | Description |
|---|---|---|---|---|
| Champions | 55.6 | 19.6 | 8,083.9 | Recent, frequent, high-spend — best customers |
| Regular / Developing | 89.9 | 3.3 | 872.9 | Moderate on all dimensions |
| At-Risk / Dormant | 474.6 | 2.2 | 575.6 | Long inactive, low engagement even when active |
| Lost & Net-Negative | 514.1 | 2.2 | -922.9 | Longest inactive, returned more than they spent |

### 5. Dashboard (`customer_segmentation_dashboard.pbix`)
Connects live to MySQL (`online_retail_clean`) and to `rfm_clustered.csv`, joined on `Customer ID`. Includes:
- KPI cards: total revenue, total customers, average order value
- Revenue by segment and customer count by segment (side-by-side, to show the "small segment, large revenue share" pattern for Champions)
- A segment-level RFM summary table
- An interactive segment slicer that filters all visuals

## Repo structure

```
├── load_data.py              # Excel -> MySQL
├── data_cleaning.sql         # raw -> clean table
├── rfm_extraction.sql        # clean table -> RFM per customer
├── extract_rfm.py            # runs the RFM query, exports to CSV
├── clustering.ipynb          # preprocessing, K-Means, cluster validation, segment naming
├── rfm_clustered.csv         # final output: RFM + cluster + segment per customer
├── customer_segmentation_dashboard.pbix
└── .gitignore
```

## Running it locally

1. Install MySQL and create a database named `online_retail`.
2. Download the [dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii) and place `online_retail_II.xlsx` in a known path; update the path in `load_data.py`.
3. Create a `.env` file in the project root with `MYSQL_PASSWORD=your_password_here` (not committed — see `.gitignore`).
4. `pip install pandas sqlalchemy pymysql openpyxl python-dotenv scikit-learn matplotlib seaborn`
5. Run `python load_data.py` to load and combine the raw data into MySQL.
6. Run `data_cleaning.sql` against the `online_retail` database to create the clean table.
7. Run `python extract_rfm.py` to extract RFM features.
8. Open `clustering.ipynb` in Jupyter and run all cells to reproduce clustering and `rfm_clustered.csv`.
9. Open `customer_segmentation_dashboard.pbix` in Power BI Desktop and refresh the data connections.

## Notes and limitations

- ~23% of raw transactions had no `Customer ID` and were excluded from this analysis. If these are systematically different (e.g. guest checkouts vs. account holders) rather than random, segments here represent account-holding customers specifically, not all buyers.
- Frequency counts distinct invoices regardless of whether part of an order was later returned; Monetary nets out returns. This is a deliberate choice, not an oversight — noted here since the two metrics handle returns differently.
