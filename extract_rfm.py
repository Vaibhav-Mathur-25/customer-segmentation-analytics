import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv

load_dotenv()

raw_password = os.getenv("MYSQL_PASSWORD")
password = quote_plus(raw_password)
engine = create_engine(f"mysql+pymysql://root:{password}@localhost/online_retail")

rfm_query = """
SELECT
    `Customer ID`,
    DATEDIFF('2011-12-10', MAX(InvoiceDate)) AS Recency,
    COUNT(DISTINCT Invoice) AS Frequency,
    ROUND(SUM(Quantity * Price), 2) AS Monetary
FROM online_retail_clean
GROUP BY `Customer ID`;
"""

print("Running RFM query...")
with engine.connect() as conn:
    rfm_df = pd.read_sql(text(rfm_query), conn)

rfm_df["Customer ID"] = rfm_df["Customer ID"].astype(int)

print(f"RFM table shape: {rfm_df.shape}")
print(rfm_df.head())

output_path = "rfm_data.csv"
rfm_df.to_csv(output_path, index=False)
print(f"Saved to {output_path}")
