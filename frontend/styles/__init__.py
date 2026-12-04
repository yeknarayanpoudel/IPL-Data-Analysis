from pathlib import Path
import streamlit as st


def load_css():

    css_file = Path(__file__).parent / "main.css"

    with open(css_file, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )