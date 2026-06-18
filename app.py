import streamlit as st
import pandas as pd
import duckdb

st.title("SQL Query Explanation")

events = pd.read_csv("events.csv", parse_dates=["ts"])

st.subheader("1. Raw Data")
st.dataframe(events)

query = """
WITH sessions AS (
  SELECT user_id, ts,
    SUM(new_sess) OVER (PARTITION BY user_id ORDER BY ts) AS session_no
  FROM (
    SELECT user_id, ts,
      CASE WHEN ts - LAG(ts) OVER w > INTERVAL '30 min'
             OR LAG(ts) OVER w IS NULL THEN 1 ELSE 0 END AS new_sess
    FROM events
    WINDOW w AS (PARTITION BY user_id ORDER BY ts)
  ) f
), starts AS (
  SELECT user_id, session_no, MIN(ts) AS started
  FROM sessions
  WHERE session_no <= 2
  GROUP BY user_id, session_no
)
SELECT user_id
FROM starts
GROUP BY user_id
HAVING MAX(CASE WHEN session_no = 2 THEN started END)
    <= MIN(CASE WHEN session_no = 1 THEN started END) + INTERVAL '7 days';
"""

st.subheader("2. SQL Code")
st.code(query, language="sql")

st.subheader("3. Final Query Output")
result = duckdb.query(query).to_df()
st.dataframe(result)
