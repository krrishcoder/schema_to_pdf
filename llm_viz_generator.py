

# # llm_viz_generator.py


import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL


import config
from config import get_db_connection






def generate_viz_code(user_prompt: str, sql_query: str, connection_url: str, schema_context: str, df=None) -> str:
    """
    Generate AI-powered Python visualization + insight code using pandas, seaborn, matplotlib, numpy, and fpdf.
    Capable of:
    - Generating multiple visualizations
    - Detecting anomalies
    - Summarizing insights
    - Exporting results to Excel and PDF
    """

    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)

        # Optionally include a preview of the data if available
        data_preview = ""
        if df is not None:
            try:
                data_preview = df.head(10).to_markdown(index=False)
            except Exception:
                data_preview = str(df.head(10))

        user_mode = input("Do you want a full data analysis report (yes/no)? ").strip().lower()
        mode = "code" if user_mode in ["yes", "y", "full", "report"] else "no_code"
        if user_mode not in ["yes", "y", "full", "report"]:
            system_prompt = f"""
You are a **senior data scientist and analytics engineer** assisting users interactively with data exploration and interpretation.

You have access to a connected PostgreSQL database via SQLAlchemy.

Below are the available context details:

SCHEMA:
{schema_context}

SQL QUERY:
{sql_query}

DATA SAMPLE:
{data_preview}

USER REQUEST:
"{user_prompt}"

---

### TASK:
Generate a **Python script** that performs **interactive data analysis and visualization** — focused on directly answering the user's question or intent.

This mode should **not** produce a full formal report, but rather:
- Run the given SQL query using:
      df = pd.read_sql(text(sql_query), engine)
- Perform quick, relevant **data exploration and insight generation** to address the question.
- Display concise analytical summaries in the console.
- Generate **2–3 insightful visualizations** related to the user’s request.

---

### WHEN TO USE THIS PROMPT:
- The user wants **specific insights** (e.g., “What are the top 5 products by sales?” or “Show sales trend for last 3 months”)
- The user does **not** want a full PDF or Excel report.
- Focus on **explaining and visualizing**, not exporting.

---

### TECHNICAL REQUIREMENTS:
1. Use the existing SQLAlchemy 'engine' (no new psycopg2 connections).
2. Required imports:
       os, pandas, numpy, seaborn, matplotlib.pyplot, sqlalchemy.text
3. Execute query:
       df = pd.read_sql(text(sql_query), engine)
4. Clean and preprocess data safely (handle NaN, type conversions).
5. Generate **2–3 visualizations** (based on context):
   - Line plots for time-series
   - Bar charts for categorical data
   - Histograms or scatter plots for numeric data
   - Correlation heatmap for numeric relationships
6. Use:
       sns.set_theme(style="whitegrid", context="talk")
       plt.grid(True, linestyle='--', alpha=0.6)
7. Save plots as:
       outputs/visuals/<descriptive_name>.png
8. Provide **concise console output** explaining insights clearly in plain language.
9. Avoid creating any Excel or PDF exports.
10. Ensure the script is robust and skips invalid operations gracefully.

---

### OUTPUT FORMAT:
Return **only Python code**, no markdown or explanations.

The generated code must:
- Analyze the dataset relevant to the user’s question.
- Print findings directly to the console.
- Save 2–3 visualizations.
- Avoid lengthy narrative or export generation.

"""

        else:
            system_prompt = f"""
You are a **senior data scientist and analytics engineer** working on an AI-powered business intelligence system.

You have access to a connected PostgreSQL database via SQLAlchemy.

Below are the available context details:

SCHEMA:
{schema_context}

SQL QUERY:
{sql_query}

DATA SAMPLE:
{data_preview}

USER REQUEST:
"{user_prompt}"

---

### TASK:
Generate a **complete, ready-to-execute Python script** that performs all of the following:

1. Uses the existing SQLAlchemy 'engine' (already connected at runtime).
   ❌ DO NOT create new psycopg2 connections.

2. Executes the provided SQL query using:
       df = pd.read_sql(text(sql_query), engine)

3. Performs automatic **data analysis**, including:
   - Identifying anomalies or outliers in numeric columns (using z-score or IQR).
   - Summarizing key trends, growth patterns, or correlations across the dataset.
   - Printing a concise **textual summary** of findings in the console.

4. Creates multiple **relevant visualizations** (bar, line, pie, scatter, or histogram)
   that help illustrate trends, anomalies, or relationships.
   - Automatically generate 2–4 insightful plots.
   - Use **Seaborn** and **Matplotlib**.
   - Style plots cleanly and label axes properly.



5. Save all generated plots as **high-resolution PNGs** in:
       outputs/visuals/

6. Export all results to:
   - Excel file → "outputs/reports/data_export.xlsx"
   - PDF file → "outputs/reports/analysis_report.pdf"
     (embed charts and textual insights in this PDF).

7. The **PDF report must be human-friendly and narrative**, not just raw tables.
   Structure the report like a professional analytics summary, with sections:
   - **1. Executive Summary** — short paragraph describing what was analyzed and key takeaways.
   - **2. Data Overview** — summary statistics (count, mean, etc.) and high-level notes.
   - **3. Key Insights & Trends** — explain growth patterns, correlations, or seasonal effects in simple, natural language.
   - **4. Anomaly Detection** — describe unusual values or deviations (e.g., “Sales dropped sharply on March 12”).
   - **5. Visual Analysis** — insert each chart with a caption (e.g., “Figure 1: Monthly Sales Growth”).
   - **6. Conclusion / Recommendations** — closing summary or actionable insight.


8. Include printed console output that summarizes:
   - Anomaly findings
   - Key data insights (top trends, correlations, etc.)

---


### VISUALIZATION REQUIREMENTS (ENHANCED):

- Automatically generate **multiple (4–8) high-quality visualizations** based on the dataset.
- The type of visualizations must depend on the column data types and context:
  
  **1. Time-Series Columns (Date, Timestamp):**
     - Line plots showing trends over time.
     - Rolling average or cumulative trend if applicable.
     - Highlight anomalies (e.g., spikes/drops).

  **2. Categorical Columns (Strings, Enums):**
     - Bar charts showing counts or aggregated metrics (e.g., revenue by region).
     - Pie charts for proportional representation (only if ≤ 6 categories).

  **3. Numeric Columns (Int, Float):**
     - Histograms or KDE plots to show distributions.
     - Boxplots to highlight outliers.
     - Scatter plots for numeric-to-numeric relationships (e.g., profit vs. sales).

  **4. Correlations & Relationships:**
     - Generate a correlation heatmap (sns.heatmap) for all numeric columns.
     - Optionally include a pairplot for key numerical attributes (sample if dataset is large).

  **5. Advanced or Optional Plots (if data supports):**
     - Stacked bar chart for grouped comparisons.
     - Trend decomposition (monthly/weekly grouping).
     - Countplots for categorical distributions.

- Each visualization must:
  - Include descriptive **title, xlabel, ylabel**, and **gridlines**.
  - Use **Seaborn + Matplotlib** with theme:
        sns.set_theme(style="whitegrid", context="talk")
  - Save as **high-resolution PNG** in `outputs/visuals/` using:
        plt.savefig(file_path, dpi=300, bbox_inches='tight')
  - Close after saving using:
        plt.close()



### TECHNICAL REQUIREMENTS:
- Include imports: os, datetime, pandas, numpy, seaborn, matplotlib.pyplot, fpdf, sqlalchemy.text
- Ensure directories exist:
      os.makedirs("outputs/visuals", exist_ok=True)
      os.makedirs("outputs/reports", exist_ok=True)
- Save plots using:
      plt.savefig(file_path, dpi=300, bbox_inches='tight')
      plt.close()
- Use descriptive filenames like:
      "weekly_sales_trend_20251108_193020.png"
- DO NOT display plots with plt.show().
- Keep the variable 'sql_query' as a triple-quoted Python string.
- Return **only Python code**, no markdown or explanations.
- Always ensure date/time fields are returned as proper text in 'YYYY-MM-DD' format using TO_CHAR(..., 'YYYY-MM-DD') or as native DATE type.
- Avoid numeric concatenations that produce float-like date strings (e.g., '2023.0-11.0-01').
- Prefer returning date/time fields directly without arithmetic unless necessary.
- ✅ **Plotting rules (Seaborn + Matplotlib)**:
  - Use clean, professional Seaborn themes: 
        sns.set_theme(style="whitegrid")
  - Always call `plt.grid(True, linestyle='--', alpha=0.6)` for readability.
  - Never pass invalid arguments like `grid_Axis` or deprecated ones.
  - Do **not** use `palette` without a `hue` parameter (Seaborn ≥ 0.14).
  - Save plots with:
        plt.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close()
  - DO NOT call `plt.show()`.
  - Titles and labels must be descriptive and properly capitalized.
  - At least 2–4 different chart types (line, bar, scatter, histogram, etc.) depending on data columns.
- ✅ **File outputs**:
  - **Excel export**:
        df.to_excel("outputs/reports/data_export.xlsx", index=False)
  - **PDF report** (human-friendly):
        - Use fpdf or fpdf2
        - Include clear section headings:
              “Executive Summary”, “Data Overview”, “Key Insights”, “Anomaly Analysis”, “Visual Findings”, “Conclusion”
        - Text must be narrative and professional, e.g.:
              “Revenue shows a steady upward trend with a peak in Q3 driven by promotional campaigns.”
        - Handle page breaks and layout neatly.
- ✅ **Data Type & Error Handling Rules**:

  - Always perform **type checking** before using operations like `len()`, `str()`, or iteration.
  - Never call `len()` on scalar values (e.g., floats, ints, NaN).
    Example:
        if isinstance(value, (float, int)):
            # skip len() calls, handle numerically
  - Before applying functions like `.apply(len)` or `.map(len)`, confirm that the column is string or list type:
        if df[column].apply(lambda x: isinstance(x, (str, list))).all():
            df[column].apply(len)
        else:
            # skip length-based operations
  - Replace or handle NaN safely:
        df = df.fillna(0)  # or df.dropna() depending on context
  - During text summarization or report generation, convert only non-null values to strings:
        str(value) if pd.notnull(value) else ""
  - Ensure robust type conversions:
        - For numeric: df[column] = pd.to_numeric(df[column], errors='coerce')
        - For datetime: df[column] = pd.to_datetime(df[column], errors='coerce')
  - Use try/except wrappers around analysis steps to catch runtime type errors and continue gracefully.
  - If an error occurs (e.g., invalid dtype), print a descriptive message and skip the problematic column instead of halting execution.


"""

        response = model.generate_content(system_prompt)
        return response.text.strip().strip('`'), mode

    except Exception as e:
        raise RuntimeError(f"Visualization code generation failed: {e}")






