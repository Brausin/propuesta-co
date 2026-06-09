"""
ui.py — Sistema de diseño de la app de propuesta-co.

Paleta oscura con acento azul, CSS global y componentes HTML reutilizables
(tarjetas, barras, badges, secciones). La app (`app/main.py`) importa de aquí
para mantener una estética coherente sin depender de widgets que rompen el tema.

Reglas de diseño:
    - Nunca usar st.metric.
    - Números tabulares con `font-variant-numeric: tabular-nums`.
"""

from __future__ import annotations

import streamlit as st

# ── Paleta de marca (propuesta-co) ────────────────────────────────────────────
COLORS = {
    "bg": "#0D1117",
    "card": "#161B22",
    "input": "#21262D",
    "border": "#30363D",
    "accent": "#4F9CF9",
    "green": "#00C896",
    "text": "#E6EDF3",
    "muted": "#8B949E",
}

_GRID = "#1E2530"


# ── Formateo numérico ────────────────────────────────────────────────────────
def fmt_cop(valor: float, simbolo: bool = True) -> str:
    """Formatea pesos colombianos: ``$ 5.000.000``."""
    s = f"{valor:,.0f}".replace(",", ".")
    return f"$ {s}" if simbolo else s


def fmt_usd(valor: float) -> str:
    """Formatea dólares: ``US$ 1,250.00``."""
    return f"US$ {valor:,.2f}"


# ── CSS global ───────────────────────────────────────────────────────────────
def apply_styles(C: dict = COLORS) -> None:
    """Inyecta el CSS global de la app (fuentes, fondos, inputs, botones)."""
    st.markdown(
        f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    * {{font-family:'Inter',sans-serif!important}}
    #MainMenu,footer,header {{visibility:hidden}}
    .block-container {{padding-top:1.2rem;padding-bottom:3rem;max-width:1180px}}
    .stApp {{background:{C['bg']}}}
    h1,h2,h3,h4,p,span,label,div {{color:{C['text']}}}
    .stTextInput input,.stNumberInput input,.stDateInput input,
    textarea,.stTextArea textarea {{
        background:{C['input']}!important;color:{C['text']}!important;
        border:1px solid {C['border']}!important;border-radius:8px!important}}
    div[data-baseweb="select"]>div {{
        background:{C['input']}!important;border:1px solid {C['border']}!important;
        border-radius:8px!important;color:{C['text']}!important}}
    .stButton>button,.stDownloadButton>button {{
        background:{C['accent']}!important;color:#06121f!important;border:none!important;
        border-radius:8px!important;font-weight:600!important;padding:.5rem 1.1rem!important;
        transition:all 150ms ease!important}}
    .stButton>button:hover,.stDownloadButton>button:hover {{
        transform:translateY(-1px)!important;box-shadow:0 4px 14px rgba(79,156,249,.25)!important}}
    .stSlider [data-baseweb="slider"] div[role="slider"] {{background:{C['accent']}!important}}
    div[data-testid="stSidebar"] {{
        background:{C['card']}!important;border-right:1px solid {C['border']}!important}}
    div[data-testid="stSidebar"] .stRadio label {{
        color:{C['text']}!important;font-weight:500;padding:2px 0}}
    div[data-testid="stExpander"] {{
        background:{C['card']}!important;border:1px solid {C['border']}!important;
        border-radius:10px!important}}
    .stDataFrame {{border:1px solid {C['border']}!important;border-radius:10px!important}}
    hr {{border-color:{C['border']}!important}}
    </style>""",
        unsafe_allow_html=True,
    )


# ── Componentes HTML ─────────────────────────────────────────────────────────
def card(label: str, valor: str, delta: str = "",
         color: str = COLORS["accent"], bg: str = COLORS["card"]) -> str:
    """Tarjeta KPI: etiqueta, valor grande tabular y delta opcional."""
    d = (f"<span style='color:{color};font-size:12px;margin-top:4px;display:block'>"
         f"{delta}</span>") if delta else ""
    return (
        f"<div style=\"background:{bg};border:1px solid {COLORS['border']};"
        f"border-radius:12px;padding:16px 20px;height:100%\">"
        f"<div style=\"color:{COLORS['muted']};font-size:11px;font-weight:600;"
        f"text-transform:uppercase;letter-spacing:.06em\">{label}</div>"
        f"<div style=\"color:{COLORS['text']};font-size:28px;font-weight:700;"
        f"font-variant-numeric:tabular-nums;margin:6px 0 2px\">{valor}</div>{d}</div>"
    )


def fila_cards(cards: list, gap: int = 12) -> str:
    """Envuelve varias tarjetas en una fila flex responsiva."""
    inner = "".join(f"<div style='flex:1;min-width:170px'>{c}</div>" for c in cards)
    return (f"<div style='display:flex;gap:{gap}px;flex-wrap:wrap;margin:6px 0'>"
            f"{inner}</div>")


def barra_h(label: str, valor: float, maximo: float,
            color: str = COLORS["accent"], detalle: str = "") -> str:
    """Barra horizontal de progreso con etiqueta y detalle a la derecha."""
    p = min(100, (valor / maximo) * 100) if maximo else 0
    return (
        f"<div style='margin:10px 0'>"
        f"<div style='display:flex;justify-content:space-between;"
        f"color:{COLORS['muted']};font-size:12px;margin-bottom:5px'>"
        f"<span style='font-weight:500'>{label}</span><span>{detalle}</span></div>"
        f"<div style='background:{_GRID};border-radius:6px;height:8px;overflow:hidden'>"
        f"<div style='width:{p:.1f}%;background:linear-gradient(90deg,{color},{color}cc);"
        f"height:8px;border-radius:6px;transition:width 400ms ease'></div></div></div>"
    )


def badge(texto: str, color: str = COLORS["accent"]) -> str:
    """Etiqueta tipo pill con color de acento."""
    return (
        f"<span style='background:{color}22;color:{color};border:1px solid {color}44;"
        f"border-radius:20px;padding:2px 10px;font-size:11px;font-weight:600'>"
        f"{texto}</span>"
    )


def seccion(titulo: str, subtitulo: str = "") -> str:
    """Encabezado de sección con título y subtítulo opcional."""
    sub = (f"<div style='color:{COLORS['muted']};font-size:13px;margin-top:2px'>"
           f"{subtitulo}</div>") if subtitulo else ""
    return (f"<div style='margin:24px 0 14px'>"
            f"<div style='color:{COLORS['text']};font-size:18px;font-weight:700'>"
            f"{titulo}</div>{sub}</div>")


def md(html: str) -> None:
    """Atajo para renderizar HTML custom."""
    st.markdown(html, unsafe_allow_html=True)
