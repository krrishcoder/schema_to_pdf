# import google.generativeai as genai
# genai.configure(api_key="AIzaSyApApqmfZOjIgKHhH1e1mi7z7FGBYX3_QE")
# model = genai.GenerativeModel("gemini-2.5-flash")
# response = model.generate_content("Say hi")
# print(response.text)
# --- Install missing dependency ---


# --- Imports ---
import psycopg2
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# --- Connection details ---
DATABASE_URL = "postgresql://postgres:postgres@database-1.cnguwaswc8vp.ap-south-1.rds.amazonaws.com:5432/postgres"

# --- SQL query ---
sql_query = """
SELECT
  p.category,
  SUM(o.total_amount) AS total_sales
FROM orders AS o
JOIN products AS p
  ON o.product_id = p.product_id
GROUP BY
  p.category
ORDER BY
  total_sales DESC;
"""

# --- Execute query and visualize ---
try:
    conn = psycopg2.connect(DATABASE_URL)
    print("✅ Connected to database")

    df = pd.read_sql(sql_query, conn)
    print("✅ Data loaded successfully")
    display(df.head())

    # Plot
    plt.figure(figsize=(12, 7))
    sns.barplot(x='category', y='total_sales', data=df, palette='viridis')
    plt.title('Total Sales by Product Category', fontsize=16)
    plt.xlabel('Product Category', fontsize=12)
    plt.ylabel('Total Sales', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.show()

except Exception as e:
    print("❌ Error:", e)
finally:
    if 'conn' in locals() and conn:
        conn.close()
        print("🔒 Connection closed.")
