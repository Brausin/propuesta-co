"""
ui.py — Sistema de diseño de la app de propuesta-co.

Paleta oscura con acento azul profesional y CTA naranja, CSS global y
componentes HTML reutilizables (tarjetas, barras, badges, secciones, iconos
SVG). La app (`app/main.py`) importa de aquí para mantener una estética
coherente sin depender de widgets que rompen el tema.

Sistema de diseño (ui-ux-pro-max · Trust & Authority):
    - Tipografía Poppins (títulos) + Open Sans (cuerpo), mood profesional.
    - Azul de confianza para datos, naranja de acción para los CTA.
    - Credenciales y referencias siempre visibles y etiquetadas.
    - Iconos SVG inline (trazo Lucide), nunca emojis como iconos.
    - Hover con feedback sin saltos de layout; focus visible;
      respeto de prefers-reduced-motion.
    - Nunca usar st.metric; números tabulares con tabular-nums.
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
    "cta": "#F97316",
    "green": "#00C896",
    "text": "#E6EDF3",
    "muted": "#8B949E",
}

_GRID = "#1E2530"
_FONT_HEAD = "'Poppins',sans-serif"
_FONT_BODY = "'Open Sans',sans-serif"


# ── Iconos SVG (trazo estilo Lucide, viewBox 24×24) ──────────────────────────
ICONS = {
    "file-text": "<path d='M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 "
                 "2-2V7Z'/><path d='M14 2v4a2 2 0 0 0 2 2h4'/>"
                 "<path d='M16 13H8M16 17H8M10 9H8'/>",
    "calculator": "<rect x='4' y='2' width='16' height='20' rx='2'/>"
                  "<line x1='8' y1='6' x2='16' y2='6'/>"
                  "<line x1='16' y1='14' x2='16' y2='18'/>"
                  "<path d='M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01"
                  "M8 18h.01M12 18h.01'/>",
    "globe": "<circle cx='12' cy='12' r='10'/>"
             "<path d='M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20'/>"
             "<path d='M2 12h20'/>",
    "layers": "<path d='m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 "
              "1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 "
              "0-1.83Z'/><path d='m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 "
              "17.65'/><path d='m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65'/>",
    "shield-check": "<path d='M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 "
                    "20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1 1 0 0 "
                    "1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z'/>"
                    "<path d='m9 12 2 2 4-4'/>",
    "user": "<path d='M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2'/>"
            "<circle cx='12' cy='7' r='4'/>",
    "download": "<path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/>"
                "<polyline points='7 10 12 15 17 10'/>"
                "<line x1='12' y1='15' x2='12' y2='3'/>",
    "history": "<path d='M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8'/>"
               "<path d='M3 3v5h5'/><path d='M12 7v5l4 2'/>",
}


def icono(nombre: str, size: int = 20, color: str = COLORS["text"]) -> str:
    """Icono SVG inline (trazo 2px, estilo Lucide)."""
    return (
        f"<svg width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' "
        f"stroke='{color}' stroke-width='2' stroke-linecap='round' "
        f"stroke-linejoin='round' style='flex-shrink:0;vertical-align:-3px'>"
        f"{ICONS[nombre]}</svg>"
    )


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
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Open+Sans:wght@400;500;600;700&display=swap');
    * {{font-family:{_FONT_BODY}!important}}
    h1,h2,h3,h4 {{font-family:{_FONT_HEAD}!important}}
    #MainMenu,footer,header {{visibility:hidden}}
    .block-container {{padding-top:1.2rem;padding-bottom:3rem;max-width:1180px}}
    .stApp {{background:{C['bg']}}}
    h1,h2,h3,h4,p,span,label,div {{color:{C['text']}}}
    ::selection {{background:{C['accent']}44}}
    ::-webkit-scrollbar {{width:10px;height:10px}}
    ::-webkit-scrollbar-track {{background:{C['bg']}}}
    ::-webkit-scrollbar-thumb {{background:{C['input']};border-radius:6px}}
    ::-webkit-scrollbar-thumb:hover {{background:{C['border']}}}

    .stTextInput input,.stNumberInput input,.stDateInput input,
    textarea,.stTextArea textarea {{
        background:{C['input']}!important;color:{C['text']}!important;
        border:1px solid {C['border']}!important;border-radius:8px!important;
        transition:border-color 150ms ease!important}}
    .stTextInput input:focus,.stNumberInput input:focus,
    .stTextArea textarea:focus {{
        border-color:{C['accent']}!important;
        box-shadow:0 0 0 1px {C['accent']}55!important}}
    div[data-baseweb="select"]>div {{
        background:{C['input']}!important;border:1px solid {C['border']}!important;
        border-radius:8px!important;color:{C['text']}!important}}

    .stButton>button,.stDownloadButton>button,.stFormSubmitButton>button {{
        background:{C['cta']}!important;color:#1A0B02!important;border:none!important;
        border-radius:8px!important;font-weight:600!important;padding:.5rem 1.2rem!important;
        cursor:pointer!important;transition:filter 180ms ease,box-shadow 180ms ease!important}}
    .stButton>button:hover,.stDownloadButton>button:hover,
    .stFormSubmitButton>button:hover {{
        filter:brightness(1.1)!important;
        box-shadow:0 4px 18px {C['cta']}40!important}}
    .stButton>button:focus-visible,.stDownloadButton>button:focus-visible {{
        outline:2px solid {C['text']}!important;outline-offset:2px!important}}

    .stSlider [data-baseweb="slider"] div[role="slider"] {{background:{C['accent']}!important}}
    .stTabs [aria-selected="true"] {{
        color:{C['text']}!important;border-bottom:2px solid {C['accent']}!important}}

    /* Sidebar: navegación tipo app moderna sobre st.radio */
    div[data-testid="stSidebar"] {{
        background:{C['card']}!important;border-right:1px solid {C['border']}!important}}
    div[data-testid="stSidebar"] .stRadio label {{
        display:flex!important;align-items:center;color:{C['muted']}!important;
        font-weight:500;padding:9px 12px!important;margin:2px 0!important;
        border-radius:8px!important;cursor:pointer!important;
        transition:background 150ms ease,color 150ms ease!important}}
    div[data-testid="stSidebar"] .stRadio label:hover {{
        background:{C['input']}55!important;color:{C['text']}!important}}
    div[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
        background:{C['input']}!important;color:{C['text']}!important;
        box-shadow:inset 3px 0 0 {C['accent']}!important}}
    div[data-testid="stSidebar"] .stRadio label:has(input:checked) p {{
        font-weight:600!important}}
    div[data-testid="stSidebar"] .stRadio label>div:first-child {{display:none!important}}

    div[data-testid="stExpander"] {{
        background:{C['card']}!important;border:1px solid {C['border']}!important;
        border-radius:10px!important}}
    .stDataFrame {{border:1px solid {C['border']}!important;border-radius:10px!important}}
    hr {{border-color:{C['border']}!important}}

    .pco-card {{transition:border-color 180ms ease,box-shadow 180ms ease}}
    .pco-card:hover {{border-color:{C['muted']}66!important;
        box-shadow:0 6px 22px rgba(4,8,17,.55)}}

    @media (prefers-reduced-motion: reduce) {{
        * {{transition:none!important;animation:none!important}}
    }}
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
        f"<div class='pco-card' style=\"background:{bg};border:1px solid "
        f"{COLORS['border']};border-radius:12px;padding:16px 20px;height:100%\">"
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


def pill_estado(texto: str, tipo: str = "ok") -> str:
    """Pill de estado con punto de color (ok=verde, alerta=naranja, info=azul)."""
    color = {"ok": COLORS["green"], "alerta": COLORS["cta"],
             "info": COLORS["accent"]}.get(tipo, COLORS["muted"])
    return (
        f"<span style='display:inline-flex;align-items:center;gap:6px;"
        f"background:{color}1A;color:{color};border:1px solid {color}44;"
        f"border-radius:20px;padding:2px 10px;font-size:11px;font-weight:600'>"
        f"<svg width='8' height='8' viewBox='0 0 8 8' fill='{color}'>"
        f"<circle cx='4' cy='4' r='4'/></svg>{texto}</span>"
    )


def seccion(titulo: str, subtitulo: str = "") -> str:
    """Encabezado de sección con título y subtítulo opcional."""
    sub = (f"<div style='color:{COLORS['muted']};font-size:13px;margin-top:2px'>"
           f"{subtitulo}</div>") if subtitulo else ""
    return (f"<div style='margin:24px 0 14px'>"
            f"<div style='color:{COLORS['text']};font-size:18px;font-weight:700;"
            f"font-family:{_FONT_HEAD}'>{titulo}</div>{sub}</div>")


def titulo_pagina(icon: str, titulo: str, subtitulo: str = "") -> None:
    """Encabezado de página: icono SVG en chip + título + subtítulo."""
    sub = (f"<div style='color:{COLORS['muted']};font-size:14px;margin-top:3px'>"
           f"{subtitulo}</div>") if subtitulo else ""
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:12px;margin:2px 0 6px'>"
        f"<div style='background:{COLORS['card']};border:1px solid "
        f"{COLORS['border']};border-radius:10px;padding:9px;display:flex'>"
        f"{icono(icon, 22, COLORS['accent'])}</div>"
        f"<div><div style='font-size:26px;font-weight:700;letter-spacing:-.01em;"
        f"font-family:{_FONT_HEAD}'>{titulo}</div>{sub}</div></div>",
        unsafe_allow_html=True,
    )


def md(html: str) -> None:
    """Atajo para renderizar HTML custom."""
    st.markdown(html, unsafe_allow_html=True)
