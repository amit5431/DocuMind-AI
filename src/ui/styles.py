from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[2]

def load_css():
    css_path = (
        BASE_DIR / "frontend" / "componenrs" / "styles" / "main.css"
    )

    with open(css_path, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


def load_html(filename):
    html_path = (
        BASE_DIR / "frontend" / "componenrs" / filename
    )

    with open(html_path, "r", encoding="utf-8") as file:
        return file.read()