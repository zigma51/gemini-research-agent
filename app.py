"""Streamlit browser interface. All research runs through the FastAPI service."""

import os

import requests
import streamlit as st
from dotenv import load_dotenv

from researcher import DEMO_QUESTION

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Mini Research Agent", page_icon="🔎", layout="wide")
st.title("Mini Research Agent")
st.caption("Explore how Gemini plans searches, collects evidence, and writes a cited research report.")

with st.sidebar:
    st.header("Research settings")
    mode = st.radio("Mode", ["Offline demo", "Live Gemini research"])
    is_demo = mode == "Offline demo"
    try:
        health = requests.get(f"{API_URL}/health", timeout=3)
        health.raise_for_status()
        api_status = health.json()
        st.success("API connected")
        if not is_demo and not api_status["live_enabled"]:
            st.warning("Configure GEMINI_API_KEY in the backend .env file.")
    except requests.RequestException:
        st.error("API offline. Start FastAPI on port 8000.")
    st.divider()
    st.markdown("**How it works**")
    st.write("Goal → Gemini planner → web search → observations → writer")
    st.caption("Each research run allows up to three searches.")

if is_demo:
    question = DEMO_QUESTION
    st.info("The demo uses a fixed question and fictional source results. No API key is required.")
    st.text_input("Research question", value=question, disabled=True)
else:
    question = st.text_area(
        "Research question", value=DEMO_QUESTION,
        max_chars=400, height=100, key="live_question",
    )

if st.button("Run research", type="primary", use_container_width=True):
    st.session_state.pop("result", None)
    if not question.strip():
        st.warning("Enter a research question first.")
    else:
        with st.spinner("Researching and writing the report…"):
            try:
                response = requests.post(
                    f"{API_URL}/research",
                    json={"question": question, "demo": is_demo},
                    timeout=180,
                )
                if response.ok:
                    st.session_state["result"] = response.json()
                else:
                    st.error(response.json().get("detail", "Research failed."))
            except (requests.RequestException, ValueError):
                st.error("Could not reach the research API. Check that FastAPI is running.")

result = st.session_state.get("result")
if result and result["demo"] == is_demo:
    st.divider()
    st.subheader(result["question"])
    col1, col2 = st.columns(2)
    col1.metric("Searches", len(result["activity"]))
    col2.metric("Sources collected", len(result["sources"]))
    report_tab, source_tab, activity_tab = st.tabs(["Report", "Sources", "Agent activity"])

    with report_tab:
        st.markdown(result["findings"])
        st.caption("Research uses search snippets. Open the original pages to verify the findings.")
        st.download_button(
            "Download Markdown report", result["report"],
            file_name="research_report.md", mime="text/markdown",
        )

    with source_tab:
        for source in result["sources"]:
            with st.expander(f"[{source['id']}] {source['title']}"):
                st.write(source["snippet"])
                st.write(source["url"])
        if not result["sources"]:
            st.write("No sources were collected.")

    with activity_tab:
        for index, action in enumerate(result["activity"], start=1):
            st.write(f"**Search {index}:** {action['query']}")
            st.caption(action["status"])
        if not result["activity"]:
            st.write("No search actions were recorded.")
