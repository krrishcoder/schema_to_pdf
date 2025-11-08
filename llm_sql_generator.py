# llm_sql_generator.py
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL

def generate_sql_from_prompt(user_prompt: str, schema_context: str, previous_context: str = None) -> str:
    """
    Generate intelligent, multi-step SQL queries from user prompt using Gemini.
    Supports live visualizations, anomaly detection, insight extraction, and data export.
    """
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)

        rag_context = previous_context or "No prior analytics context."

        system_prompt = f"""
You are an expert data analyst and AI analytics assistant.

You have access to a PostgreSQL database with the following schema:
{schema_context}

Your goal is to generate **optimized, context-aware SQL queries** based on the user’s request.

USER REQUEST:
"{user_prompt}"

PAST CONTEXT (for RAG reasoning):
{rag_context}

TASK:
1. Analyze the user's intent — is it about trends, anomalies, insights, comparisons, exports, or visualization?
2. Write one or more SQL queries (if necessary) that best fulfill this intent.
   For example:
   - For "live visualizations" → generate time-series or category aggregation queries.
   - For "detect anomalies" → generate queries grouping by time (week/month) with SUM/AVG for detecting spikes.
   - For "deliver insights" → generate comparative queries (region vs category, product vs month, etc.).
   - For "export results" → generate a detailed table query with all relevant columns.

REQUIREMENTS:
- Return only the SQL code (no markdown, no explanation).
- If multiple related SQL queries are needed, separate them clearly with comments, e.g.:

  -- Query 1: Main metric aggregation
  SELECT ...

  -- Query 2: Anomaly detection (spikes/drops)
  SELECT ...

  -- Query 3: Export detailed data
  SELECT ...

- Always ensure proper PostgreSQL syntax.
- Prefer grouping, window functions, and time-based analysis where appropriate.
- Use table joins based on inferred relationships.
- Use aliases and readable column names.
- Ensure the output columns have clear analytical meaning.

EXAMPLES:
If user says "Show total sales by product category", return a grouped aggregation.
If user says "Detect sales anomalies last quarter", return a time-series aggregation query.
If user says "Compare region performance", return a regional group-by query with average or total metrics.
If user says "Export detailed order data", return a SELECT * with JOINed context.

Return ONLY the final SQL(s) — no markdown, no commentary.
        """

        response = model.generate_content(system_prompt)
        sql_output = response.text.strip().strip('`')

        return sql_output

    except Exception as e:
        raise RuntimeError(f"SQL generation failed: {e}")







