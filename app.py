"""Streamlit research workspace powered by the FastAPI service."""

import json
import os

import requests
import streamlit as st
from dotenv import load_dotenv

from researcher import DEMO_QUESTION, MAX_SEARCHES

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
STAGES = (
    ("Plan", "Choose search direction"),
    ("Research", "Gather relevant sources"),
    ("Review", "Check and fill gaps"),
    ("Write", "Generate a cited brief"),
)
REVIEW_LABELS = {
    "sufficient": "Sufficient for a brief",
    "needs_search": "Evidence gaps remain",
    "unavailable": "Review unavailable",
}

st.set_page_config(page_title="Mini Research Agent", page_icon="🔎", layout="wide")
st.markdown(
    """
    <style>
    .block-container {max-width: 1120px; padding-top: 2.7rem; padding-bottom: 3rem;}
    .research-stages {
        display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px; margin: 0 0 1rem;
    }
    .research-stage {
        display: flex; flex-direction: column; gap: 8px; min-height: 110px;
        padding: 14px; border-radius: 12px; border: 1px solid #CFDDD7;
        background: #FFFFFF; color: #29413A;
    }
    .research-stage.active { border: 2px solid #126D60; background: #E8F4EE; }
    .research-stage.complete { background: #E8F4EE; border-color: #A7CDBD; }
    .stage-number {
        width: 28px; height: 28px; border-radius: 50%; background: #E9F0ED;
        display: grid; place-items: center; font-size: 13px; font-weight: 700;
    }
    .research-stage.active .stage-number, .research-stage.complete .stage-number {
        color: white; background: #126D60;
    }
    .stage-title {font-size: 16px; font-weight: 700;}
    .stage-detail {font-size: 13px; color: #516860; line-height: 1.35;}
    [data-testid="stMetric"] {
        border: 1px solid #D3DFD9; border-radius: 12px; padding: 12px 16px; background: #FFFFFF;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {border-radius: 14px;}
    @media(max-width: 750px) {
        .research-stages {grid-template-columns: repeat(2, minmax(0, 1fr));}
        .research-stage {min-height: 90px;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def show_stages(placeholder, current=0, finished=False):
    """Render the current stage without exposing raw model messages."""
    cards = []
    for number, (title, detail) in enumerate(STAGES, start=1):
        complete = finished or number < current
        state = "complete" if complete else "active" if number == current else ""
        icon = "✓" if complete else str(number)
        cards.append(
            f'<div class="research-stage {state}">'
            f'<span class="stage-number">{icon}</span>'
            f'<span class="stage-title">{title}</span>'
            f'<span class="stage-detail">{detail}</span></div>'
        )
    placeholder.markdown(f'<div class="research-stages">{"".join(cards)}</div>', unsafe_allow_html=True)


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
            st.warning("Set GEMINI_API_KEY in .env.")
    except requests.RequestException:
        st.error("API offline. Start FastAPI on port 8000.")
    st.divider()
    st.markdown("**Research budget**")
    st.caption(f"Up to {MAX_SEARCHES} searches, including one reserved for reviewer feedback.")
    st.markdown("**Learning goal**")
    st.caption("Observe how an agent uses tools, evaluates evidence, and adapts its actions.")

st.title("Mini Research Agent")
st.markdown("Research a question, follow Gemini's decisions, and export a source-backed brief.")
st.markdown("#### What would you like to research?")

with st.container(border=True):
    if is_demo:
        question = DEMO_QUESTION
        st.text_input("Research question", value=question, disabled=True, label_visibility="collapsed")
        st.caption("Offline walkthrough · fictional sources, no Gemini key needed.")
    else:
        question = st.text_area(
            "Research question", value=DEMO_QUESTION, max_chars=400,
            height=100, key="live_question", label_visibility="collapsed",
        )
        st.caption("Live search · the reviewer can ask for one targeted follow-up.")
    submitted = st.button("Start research", type="primary", use_container_width=True)

result = st.session_state.get("result")
if not result or result["demo"] != is_demo or result["question"] != question:
    result = None
st.markdown("#### Agent workflow")
stages = st.empty()
show_stages(stages, finished=result is not None)

if submitted:
    st.session_state.pop("result", None)
    result = None
    show_stages(stages)
    if not question.strip():
        st.warning("Enter a research question first.")
    else:
        with st.status("Step 1 of 4 · Starting research", expanded=True) as status:
            current = st.empty()
            current.write("Connecting to the research API.")
            show_stages(stages, current=1)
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
                                show_stages(stages, current=event["step"])
                                status.update(
                                    label=f"Step {event['step']} of 4 · {event['label']}",
                                    expanded=True,
                                )
                                current.write(event["message"])
                            elif event["type"] == "result":
                                result = event["result"]
                                st.session_state["result"] = result
                                show_stages(stages, finished=True)
                                status.update(label="Research complete · 4 of 4 stages", state="complete", expanded=False)
                                current.write("Your report is ready.")
                                break
                            elif event["type"] == "error":
                                status.update(label="Research interrupted", state="error")
                                current.error(event["message"])
                                break
                        else:
                            status.update(label="Research interrupted", state="error")
                            current.error("The API ended the response before the report was ready.")
            except (requests.RequestException, ValueError):
                status.update(label="Research interrupted", state="error")
                current.error("Could not reach the research API. Check that FastAPI is running.")

if result:
    st.divider()
    st.subheader("Research brief")
    st.write(result["question"])
    reviews = result.get("reviews", [])
    final_review = reviews[-1] if reviews else {"decision": "unavailable", "summary": "No evidence review was recorded."}
    searches, sources = st.columns(2)
    searches.metric("Searches performed", len(result["activity"]))
    sources.metric("Unique sources", len(result["sources"]))
    st.markdown(f"**Evidence review:** {REVIEW_LABELS[final_review['decision']]}")
    st.caption(final_review["summary"])
    if final_review["decision"] == "needs_search":
        st.caption("The follow-up search budget is used. The report may have remaining gaps.")

    report_tab, source_tab, activity_tab = st.tabs(["Report", f"Sources ({len(result['sources'])})", "Agent decisions"])

    with report_tab:
        with st.container(border=True):
            st.markdown(result["findings"])
            st.caption("The report uses search snippets. Verify findings with the original pages.")
        st.download_button(
            "Download report", result["report"], file_name="research_report.md", mime="text/markdown",
        )

    with source_tab:
        for source in result["sources"]:
            with st.expander(f"[{source['id']}] {source['title']}"):
                st.write(source["snippet"])
                st.write(source["url"])
        if not result["sources"]:
            st.write("No sources were collected.")

    with activity_tab:
        st.markdown("**1 · Plan**")
        st.caption("Gemini selected a search based on your question.")
        st.markdown("**2 · Research**")
        for index, action in enumerate(result["activity"], start=1):
            if action.get("purpose") == "Reviewer follow-up":
                continue
            st.write(f"Search {index}: {action['query']}")
            st.caption(action["status"])
        st.markdown("**3 · Review**")
        for index, review in enumerate(reviews):
            st.write(REVIEW_LABELS[review["decision"]])
            st.caption(review["summary"])
            if index == 0:
                for action in result["activity"]:
                    if action.get("purpose") == "Reviewer follow-up":
                        st.write(f"Follow-up search: {action['query']}")
                        st.caption(action["status"])
        st.markdown("**4 · Write**")
        st.caption("The writer summarized the collected evidence and its limitations.")
