import json
import streamlit as st

from .config import PAGE_ICON, PAGE_LAYOUT, PAGE_TITLE
from .services import (
    compare_design_options,
    generate_design_artifacts,
    review_design_risks,
)


SESSION_KEYS = [
    "parsed_json",
    "parsed_json_pretty",
    "architecture",
    "ppa",
    "verilog",
    "questions",
    "review",
    "comparison",
]

SAMPLE_PROMPT = (
    "Design a 16-bit ALU optimized for low power with add, subtract, AND, OR, "
    "and XOR operations for an embedded controller."
)


def init_session_state() -> None:
    for key in SESSION_KEYS:
        if key not in st.session_state:
            st.session_state[key] = None


def render_sidebar() -> None:
    with st.sidebar:
        st.subheader("What this demo does")
        st.write(
            "Turns a natural language chip design request into structured design intent, "
            "architecture suggestions, PPA reasoning, Verilog scaffolding, design review, "
            "and design-option comparison."
        )
        st.markdown(
            "**Try:** `Design a 16-bit ALU optimized for low power with add, subtract, AND, OR, and XOR operations.`"
        )


def render_artifacts(user_input: str) -> None:
    left, right = st.columns(2)

    with left:
        st.subheader("Structured Design Intent")
        st.json(st.session_state.parsed_json)

        st.subheader("Frontend Architecture Proposal")
        st.markdown(st.session_state.architecture)

        st.subheader("Copilot Follow-Ups")
        st.markdown(st.session_state.questions)

    with right:
        st.subheader("QoR / PPA Tradeoffs")
        st.markdown(st.session_state.ppa)

        st.subheader("Verilog Stub")
        st.code(st.session_state.verilog, language="verilog")

    st.markdown("---")

    if st.session_state.review is None:
        if st.button("Review Design Risks", key="review_button"):
            with st.spinner("Reviewing design risks..."):
                try:
                    st.session_state.review = review_design_risks(
                        user_input, st.session_state.parsed_json_pretty
                    )
                except Exception as error:
                    st.error(f"Error: {error}")
    else:
        st.subheader("Convergence Risks")
        st.markdown(st.session_state.review)

    st.markdown("---")

    if st.session_state.comparison is None:
        if st.button("Compare Design Options", key="compare_button"):
            with st.spinner("Comparing design options..."):
                try:
                    st.session_state.comparison = compare_design_options(
                        st.session_state.parsed_json_pretty
                    )
                except Exception as error:
                    st.error(f"Error: {error}")
    else:
        st.subheader("Design Option Comparison")
        st.markdown(st.session_state.comparison)


def run_app() -> None:
    st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON, layout=PAGE_LAYOUT)
    render_sidebar()
    init_session_state()

    user_input = st.text_area("Enter a chip design request", value=SAMPLE_PROMPT, height=140)
    generate_clicked = st.button("Generate Design Artifacts", type="primary")

    if generate_clicked:
        if not user_input.strip():
            st.error("Please enter a design request.")
        else:
            with st.spinner("Generating design artifacts..."):
                try:
                    artifacts = generate_design_artifacts(user_input)
                    for key, value in artifacts.items():
                        st.session_state[key] = value
                    st.session_state.review = None
                    st.session_state.comparison = None
                except Exception as error:
                    st.error(f"Error: {error}")

    if st.session_state.parsed_json is not None:
        render_artifacts(user_input)
