import streamlit as st
import json
import pandas as pd

def load_data():
    with open("new_ai_keys.json", "r", encoding="utf-8") as f:
        keys = json.load(f)
    with open("data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return keys, data

keys, data = load_data()

st.sidebar.title("Select AI Key")
selected_key = st.sidebar.selectbox("AI Key", keys)

if st.sidebar.button("Refresh Data"):
    keys, data = load_data()

filtered_data = [d for d in data if str(d.get("ai_key_new")) == str(selected_key)]

st.title(f"Data Dashboard for AI Key: {selected_key}")

if not filtered_data:
    st.warning("No data found for this key.")
else:
    df = pd.DataFrame(filtered_data)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").astype(int)

    st.metric(label="Total Questions", value=len(df), delta=len(df)-30)

    default_question_types = [
        'Aiddir / Aid Deyil',
        'Anlayışı Müəyyən Etmə',
        'Doğru / Yanlış',
        'Situasiya',
        'Standard',
        'Uyğunlaşma'
        ]

    def create_summary_table(df, where_filter):
        df_filtered = df[df["where_to_use"].apply(lambda x: where_filter in x)]
        if df_filtered.empty:
            return pd.DataFrame()
        table_data = {}
        all_types = default_question_types + [qt for qt in df_filtered["question_type"].unique().tolist() if qt not in default_question_types]
        for qt in all_types:
            row = []
            for rating in range(1, 6):
                count = df_filtered[(df_filtered["question_type"] == qt) & (df_filtered["rating"] == rating)].shape[0]
                row.append(count)
            table_data[qt] = row
        summary_df = pd.DataFrame(table_data, index=["⭐"*i for i in range(1, 6)])
        return summary_df.T  # transpose so question_type in rows
    
    def style_counts(df):
        return df.style.background_gradient(
            cmap='Blues',  # you can change to 'Reds', 'Greens', etc.
            axis=None       # color by all values, not row-wise
        )

    # Summative table
    st.subheader("Summativ")
    summative_table = create_summary_table(df, "Summativ")
    if summative_table.empty:
        st.info("No data")
    else:
        st.table(style_counts(summative_table))

    # Formative table
    st.subheader("Formativ")
    formative_table = create_summary_table(df, "Formativ")
    if formative_table.empty:
        st.info("No data")
    else:
        st.table(style_counts(formative_table))

    # Full data table
    st.subheader("All Data Rows")

    desired_order = [
        "question_body",
        "A",
        "B",
        "C",
        "D",
        "E",
        "true_answer_corrected",
        "answer_explanation",
        "question_type",
        "rating",
        "where_to_use",
        "quality_check",
        "project",
        "id",
        "ai_key",
        "ai_key_new"
    ]

    df = df[[col for col in desired_order if col in df.columns]]

    st.dataframe(df)
