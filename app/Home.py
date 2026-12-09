"""Point d'entrée et navigation du laboratoire."""

from pathlib import Path

import streamlit as st

from app.components.home import render_home

ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="RSA-X-Lab", page_icon="🔐", layout="wide")
st.html(ROOT / "assets" / "lab.css")
st.logo(str(ROOT / "assets" / "brand.png"), size="large")

page = st.navigation(
    [
        st.Page(
            render_home, title="Vue d’ensemble", icon=":material/space_dashboard:", default=True
        ),
        st.Page("pages/01_RSA_Generator.py", title="Générateur RSA", icon=":material/key:"),
        st.Page(
            "pages/02_Attack_Center.py", title="Audit des clés", icon=":material/verified_user:"
        ),
        st.Page("pages/03_Key_Recovery.py", title="Calculs RSA", icon=":material/calculate:"),
        st.Page("pages/04_Benchmark.py", title="Mesures", icon=":material/monitoring:"),
        st.Page("pages/05_Challenge.py", title="Défi RSA", icon=":material/flag:"),
        st.Page("pages/06_Reports.py", title="Rapports", icon=":material/description:"),
    ]
)
page.run()
