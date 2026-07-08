import streamlit as st
import requests
from collections import Counter
from database import init_db, save_results, load_history, DB_FILE

API_URL = "http://127.0.0.1:8000/analyze"

init_db()

st.set_page_config(page_title="Feedback Analyzer", page_icon="📝")
st.title("📝 Customer Feedback Analyzer")
st.write("Paste your customer reviews below, one review per line.")

reviews_text = st.text_area("Reviews", height=200)

if st.button("Analyze"):
    reviews = [line.strip() for line in reviews_text.split("\n") if line.strip()]

    if not reviews:
        st.warning("Please paste at least one review.")
    else:
        results = []
        with st.spinner("Analyzing with Mistral AI..."):
            for review in reviews:
                try:
                    response = requests.post(API_URL, json={"text": review})
                    if response.status_code == 200:
                        data = response.json()
                        results.append({
                            "review": review,
                            "label": data.get("label", "unknown"),
                            "score": data.get("score", 0),
                            "theme": data.get("theme", "general"),
                        })
                except Exception:
                    results.append({"review": review, "label": "error", "score": 0, "theme": "error"})
        
        st.session_state.results = results

if "results" in st.session_state:
    results = st.session_state.results
    st.subheader("Results")
    st.dataframe(results)

    scores = [r["score"] for r in results if r["label"] != "error"]
    themes = [r["theme"] for r in results if r["theme"] != "error"]

    if scores:
        col1, col2 = st.columns(2)
        col1.metric("Average score", round(sum(scores) / len(scores), 1))
        col2.metric("Total Reviews", len(results))

    if themes:
        top_theme = Counter(themes).most_common(1)[0][0]
        st.info(f"Customers talk most about: **{top_theme}**")

    if st.button("💾 Save to database"):
        save_results(results)
        st.success(f"Saved {len(results)} reviews to {DB_FILE}")

with st.expander("📚 Saved history"):
    history = load_history()
    if history:
        st.write(f"Total saved: {len(history)}")
        st.table([{"review": r[0], "label": r[1], "score": r[2], "theme": r[3]} for r in history])