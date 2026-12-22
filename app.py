"""Streamlit browser interface. All research runs through the FastAPI service."""

import json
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
        with st.status("Step 1 of 3 · Starting research", expanded=True) as status:
            current = st.empty()
            current.write("Connecting to the research API.")
            try:
                with requests.post(
                    f"{API_URL}/research/stream",
                    json={"question": question, "demo": is_demo},
                    timeout=180,
                    stream=True,
                ) as response:
                    if not response.ok:
                        detail = response.json().get("detail", "Research failed.")
                        status.update(label="Couldn't start research", state="error")
                        current.error(detail if isinstance(detail, str) else "Check the research question.")
                    else:
                        for line in response.iter_lines(chunk_size=1):
                            if not line:
                                continue
                            event = json.loads(line)
                            if event["type"] == "progress":
                                status.update(label=f"Step {event['step']} of 3 · {event['label']}")
                                current.write(event["message"])
                            elif event["type"] == "result":
                                st.session_state["result"] = event["result"]
                                status.update(label="Research complete · 3 of 3 stages", state="complete", expanded=False)
                                current.write("The report is ready to explore below.")
                            elif event["type"] == "error":
                                status.update(label="Research interrupted", state="error")
                                current.error(event["message"])
                                break
                        else:
                            if "result" not in st.session_state:
                                status.update(label="Research interrupted", state="error")
                                current.error("The API ended the response before the report was ready.")
            except (requests.RequestException, ValueError):
                status.update(label="Research interrupted", state="error")
                current.error("Could not reach the research API. Check that FastAPI is running.")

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
        st.markdown("**1 · Planning**")
        st.caption("The planner received the question and decided what to look for.")
        st.markdown("**2 · Gathering evidence**")
        for index, action in enumerate(result["activity"], start=1):
            st.write(f"**Search {index}:** {action['query']}")
            st.caption(action["status"])
        if not result["activity"]:
            st.write("No search actions were recorded.")
        st.markdown("**3 · Writing**")
        st.caption("A report was created using the collected snippets." if result["sources"] else "A summary was created because no sources were collected.")
