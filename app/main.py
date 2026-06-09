"""
main.py — propuesta-co · Generador de propuestas para freelancers colombianos.

App Streamlit con cuatro páginas:

    📋 Generador        — arma y descarga la propuesta en PDF.
    💡 Calculadora      — rangos de tarifa, precio/hora y presupuesto.
    💱 Propuesta en USD — equivalente en dólares con TRM en vivo.
    📚 Plantillas       — catálogo de servicios listos para usar.

Ejecutar:
    streamlit run app/main.py
"""

import sys
from pathlib import Path

# Permite importar el paquete tanto instalado como desde ./src
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

import ui
from ui import COLORS as C, card, fila_cards, barra_h, badge, seccion, md


st.set_page_config(
    page_title="propuesta-co · Propuestas para freelancers",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)
ui.apply_styles()

PAGINAS = ["📋 Generador", "💡 Calculadora", "💱 Propuesta en USD", "📚 Plantillas"]


# ─────────────────────────────────────────────────────────────────────────────
# PÁGINAS (implementadas en los siguientes commits)
# ─────────────────────────────────────────────────────────────────────────────
def _datos_freelancer() -> dict:
    """Formulario persistente con los datos del freelancer (session_state)."""
    completos = bool(st.session_state.get("f_nombre"))
    with st.expander("👤 Tus datos (se guardan para todas tus propuestas)",
                     expanded=not completos):
        c1, c2 = st.columns(2)
        c1.text_input("Nombre completo", key="f_nombre")
        c2.text_input("Título profesional", key="f_titulo")
        c3, c4 = st.columns(2)
        c3.text_input("Email", key="f_email")
        c4.text_input("Teléfono", key="f_telefono")
    return {
        "nombre_freelancer": st.session_state.get("f_nombre", ""),
        "titulo_profesional": st.session_state.get("f_titulo", ""),
        "email_freelancer": st.session_state.get("f_email", ""),
        "telefono_freelancer": st.session_state.get("f_telefono", ""),
    }


def pagina_generador():
    md("<div style='font-size:26px;font-weight:700'>📋 Generador de propuestas</div>")
    md(f"<div style='color:{C['muted']};font-size:14px'>Arma tu propuesta a partir "
       "de una plantilla y descárgala en PDF.</div>")

    freelancer = _datos_freelancer()


def pagina_calculadora():
    md("<div style='font-size:26px;font-weight:700'>💡 Calculadora de tarifas</div>")
    md(f"<div style='color:{C['muted']};font-size:14px'>Cuánto cobrar por hora y por "
       "proyecto, sin trabajar gratis.</div>")


def pagina_usd():
    md("<div style='font-size:26px;font-weight:700'>💱 Propuesta en USD</div>")
    md(f"<div style='color:{C['muted']};font-size:14px'>Tu propuesta en dólares con "
       "la TRM del día.</div>")


def pagina_plantillas():
    md("<div style='font-size:26px;font-weight:700'>📚 Plantillas de servicio</div>")
    md(f"<div style='color:{C['muted']};font-size:14px'>Catálogo con tarifas de "
       "referencia para el mercado colombiano.</div>")


# ─────────────────────────────────────────────────────────────────────────────
# NAVEGACIÓN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    # Valores de ejemplo para los datos del freelancer (editables y persistentes).
    for clave, valor in {
        "f_nombre": "Ana García",
        "f_titulo": "Desarrolladora web",
        "f_email": "ana@ejemplo.co",
        "f_telefono": "",
    }.items():
        st.session_state.setdefault(clave, valor)

    # Navegación programática pendiente (p. ej. «Usar plantilla»).
    if "nav" not in st.session_state:
        st.session_state.nav = PAGINAS[0]
    if st.session_state.get("ir_a") in PAGINAS:
        st.session_state.nav = st.session_state.pop("ir_a")

    with st.sidebar:
        md("<div style='font-size:22px;font-weight:700;padding:4px 0 2px'>"
           "📝 propuesta&#8209;co</div>"
           f"<div style='color:{C['muted']};font-size:12px;margin-bottom:14px'>"
           "Propuestas profesionales · Colombia</div>")
        st.radio("Navegación", PAGINAS, key="nav", label_visibility="collapsed")

    pagina = st.session_state.nav
    if pagina.endswith("Generador"):
        pagina_generador()
    elif pagina.endswith("Calculadora"):
        pagina_calculadora()
    elif pagina.endswith("USD"):
        pagina_usd()
    elif pagina.endswith("Plantillas"):
        pagina_plantillas()


if __name__ == "__main__":
    main()
