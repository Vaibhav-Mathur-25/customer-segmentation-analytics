import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv

load_dotenv()

file_path = r"C:\Users\vibho\Downloads\online+retail+ii\online_retail_II.xlsx"

print("Reading sheet: Year 2009-2010 ...")
df_2009 = pd.read_excel(file_path, sheet_name="Year 2009-2010")

print("Reading sheet: Year 2010-2011 ...")
df_2010 = pd.read_excel(file_path, sheet_name="Year 2010-2011")

assert list(df_2009.columns) == list(df_2010.columns), \
    f"Column mismatch!\n2009-2010: {list(df_2009.columns)}\n2010-2011: {list(df_2010.columns)}"

print("Columns match. Proceeding to combine.")

df = pd.concat([df_2009, df_2010], ignore_index=True)
print(f"Combined shape: {df.shape}")

raw_password = os.getenv("MYSQL_PASSWORD")
password = quote_plus(raw_password)
engine = create_engine(f"mysql+pymysql://root:{password}@localhost/online_retail")

print("Writing to MySQL... this may take a minute for ~1M rows.")
df.to_sql("online_retail_raw", con=engine, if_exists="replace", index=False)

print("Done. Table 'online_retail_raw' created in database 'online_retail'.")