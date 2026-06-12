"""
ui.py — Sistema de diseño de la app de propuesta-co.

Sistema de diseño (ui-ux-pro-max · "Minimalism & Swiss Style" —
ver design-system/propuesta-co/MASTER.md):
    - Tema CLARO profesional B2B: fondo #F8FAFC, superficies blancas,
      bordes hairline #E4E7EB y sombras discretas. "Navy professional
      + paid green": navy #1E3A5F para identidad y jerarquía, azul #2563EB
      para foco/info y verde #047857 para dinero y acciones (CTA con
      contraste ≥4.5:1 sobre blanco).
    - Tipografía Plus Jakarta Sans (300–700); números con tabular-nums.
    - Mucho espacio en blanco, jerarquía tipográfica clara, grid simple;
      sin decoración excesiva, sin sombras complejas ni efectos 3D
      (anti-patrones del design system).
    - Iconos SVG inline (trazo Lucide), nunca emojis como iconos.
    - Hover con feedback sin saltos de layout (150–250 ms), focus visible,
      prefers-reduced-motion respetado, cursor pointer en lo clickeable.
    - Nunca usar st.metric; los KPI usan tarjetas HTML propias.
"""

from __future__ import annotations

import streamlit as st

# ── Paleta de marca (Swiss claro · navy + verde) ─────────────────────────────
COLORS = {
    "bg": "#F8FAFC",        # fondo general
    "card": "#FFFFFF",      # superficies
    "input": "#FFFFFF",
    "border": "#E4E7EB",    # hairline
    "navy": "#1E3A5F",      # identidad / títulos
    "accent": "#2563EB",    # foco, enlaces, info (4.5:1 sobre blanco)
    "cta": "#047857",       # acción / dinero (5.9:1 con texto blanco)
    "green": "#047857",     # positivo / "te pagan"
    "amber": "#B45309",     # advertencias (4.6:1 sobre blanco)
    "red": "#DC2626",       # errores / negativos
    "text": "#0F172A",
    "muted": "#57606A",     # 4.9:1 sobre #F8FAFC
    "subtle": "#F1F3F5",    # fondos suaves (hover, pistas)
}

_GRID = "#E9EDF2"
_FONT = "'Plus Jakarta Sans','Segoe UI',sans-serif"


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
    "info": "<circle cx='12' cy='12' r='10'/><path d='M12 16v-4M12 8h.01'/>",
    "check-circle": "<path d='M21.8 10A10 10 0 1 1 17 3.34'/>"
                    "<path d='m9 11 3 3L22 4'/>",
    "alert-triangle": "<path d='m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 "
                      "4 21h16a2 2 0 0 0 1.73-3Z'/><path d='M12 9v4M12 17h.01'/>",
    "inbox": "<polyline points='22 12 16 12 14 15 10 15 8 12 2 12'/>"
             "<path d='M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45"
             "-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z'/>",
}


def icono(nombre: str, size: int = 20, color: str = COLORS["navy"]) -> str:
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
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    * {{font-family:{_FONT}!important}}
    #MainMenu,footer,header {{visibility:hidden}}
    .block-container {{padding-top:1.4rem;padding-bottom:3.5rem;max-width:1140px}}
    .stApp {{background:{C['bg']}}}
    h1,h2,h3,h4 {{color:{C['navy']}!important;letter-spacing:-.01em}}
    p,span,label,li {{color:{C['text']}}}
    ::selection {{background:{C['accent']}26}}
    ::-webkit-scrollbar {{width:10px;height:10px}}
    ::-webkit-scrollbar-track {{background:transparent}}
    ::-webkit-scrollbar-thumb {{background:#CDD3DC;border-radius:6px}}
    ::-webkit-scrollbar-thumb:hover {{background:#B6BEC9}}

    /* Inputs: superficies blancas, foco azul visible */
    .stTextInput input,.stNumberInput input,.stDateInput input,
    textarea,.stTextArea textarea {{
        background:{C['input']}!important;color:{C['text']}!important;
        border:1px solid {C['border']}!important;border-radius:8px!important;
        transition:border-color 160ms ease,box-shadow 160ms ease!important}}
    .stTextInput input:focus,.stNumberInput input:focus,
    .stDateInput input:focus,.stTextArea textarea:focus {{
        border-color:{C['accent']}!important;
        box-shadow:0 0 0 2px {C['accent']}33!important}}
    .stTextInput input::placeholder,.stTextArea textarea::placeholder {{
        color:#9AA3AE!important}}
    .stNumberInput button {{background:transparent!important;
        color:{C['muted']}!important;cursor:pointer!important}}
    .stNumberInput button:hover {{color:{C['navy']}!important}}
    div[data-baseweb="select"]>div {{
        background:{C['input']}!important;border:1px solid {C['border']}!important;
        border-radius:8px!important;color:{C['text']}!important;
        cursor:pointer!important;transition:border-color 160ms ease!important}}
    div[data-baseweb="select"]>div:hover {{border-color:{C['accent']}66!important}}
    li[role="option"] {{cursor:pointer!important}}

    /* Botones: CTA verde sólido (primario) y contorno navy (secundario) */
    .stButton>button,.stDownloadButton>button,.stFormSubmitButton>button {{
        border-radius:8px!important;font-weight:600!important;
        padding:.5rem 1.2rem!important;cursor:pointer!important;
        transition:background 160ms ease,box-shadow 160ms ease,
                   border-color 160ms ease!important}}
    .stButton>button[kind="primary"],.stFormSubmitButton>button {{
        background:{C['cta']}!important;color:#FFFFFF!important;
        border:1px solid {C['cta']}!important}}
    .stButton>button[kind="primary"]:hover,.stFormSubmitButton>button:hover {{
        background:#065F46!important;
        box-shadow:0 4px 14px {C['cta']}40!important}}
    .stButton>button[kind="secondary"],.stDownloadButton>button {{
        background:{C['card']}!important;color:{C['navy']}!important;
        border:1px solid {C['border']}!important}}
    .stButton>button[kind="secondary"]:hover,.stDownloadButton>button:hover {{
        border-color:{C['navy']}66!important;background:{C['subtle']}!important}}
    .stButton>button:focus-visible,.stDownloadButton>button:focus-visible,
    .stFormSubmitButton>button:focus-visible {{
        outline:2px solid {C['accent']}!important;outline-offset:2px!important}}

    /* Tabs y slider */
    .stTabs [data-baseweb="tab"] {{color:{C['muted']}!important;cursor:pointer}}
    .stTabs [aria-selected="true"] {{color:{C['navy']}!important;
        border-bottom:2px solid {C['cta']}!important}}
    .stSlider [data-testid="stSliderThumbValue"] {{
        color:{C['cta']}!important;font-variant-numeric:tabular-nums}}
    .stSlider [data-testid="stTickBar"] div {{color:{C['muted']}!important}}
    .stCheckbox label,.stRadio label,.stToggle label {{cursor:pointer!important}}

    /* Sidebar: panel blanco con navegación tipo app */
    div[data-testid="stSidebar"] {{
        background:{C['card']}!important;border-right:1px solid {C['border']}!important}}
    div[data-testid="stSidebar"] .stRadio label {{
        display:flex!important;align-items:center;color:{C['muted']}!important;
        font-weight:500;padding:9px 12px!important;margin:2px 0!important;
        border-radius:8px!important;cursor:pointer!important;
        transition:background 150ms ease,color 150ms ease!important}}
    div[data-testid="stSidebar"] .stRadio label:hover {{
        background:{C['subtle']}!important;color:{C['navy']}!important}}
    div[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
        background:#EAF1F8!important;color:{C['navy']}!important;
        box-shadow:inset 3px 0 0 {C['cta']}!important}}
    div[data-testid="stSidebar"] .stRadio label:has(input:checked) p {{
        font-weight:700!important}}
    div[data-testid="stSidebar"] .stRadio label:has(input:focus-visible) {{
        outline:2px solid {C['accent']}!important;outline-offset:1px!important}}
    div[data-testid="stSidebar"] .stRadio label>div:first-child {{display:none!important}}

    /* Paneles, tablas, alertas */
    div[data-testid="stExpander"] {{
        background:{C['card']}!important;border:1px solid {C['border']}!important;
        border-radius:10px!important}}
    div[data-testid="stExpander"] summary {{cursor:pointer!important}}
    div[data-testid="stExpander"] summary:focus-visible {{
        outline:2px solid {C['accent']}!important;outline-offset:2px!important}}
    .stDataFrame,div[data-testid="stDataEditor"] {{
        border:1px solid {C['border']}!important;border-radius:10px!important;
        background:{C['card']}!important}}
    .stAlert {{background:{C['card']}!important;
        border:1px solid {C['border']}!important;border-radius:10px!important}}
    hr {{border-color:{C['border']}!important}}
    .stCaption,.stCaption p,div[data-testid="stCaptionContainer"] p {{
        color:{C['muted']}!important}}
    code {{font-variant-numeric:tabular-nums}}

    /* Tarjeta Swiss reutilizable */
    .pco-card {{
        background:{C['card']};border:1px solid {C['border']};
        border-radius:12px;box-shadow:0 1px 2px rgba(15,23,42,.05);
        transition:border-color 180ms ease,box-shadow 180ms ease}}
    .pco-card:hover {{border-color:{C['navy']}40;
        box-shadow:0 6px 18px rgba(15,23,42,.08)}}
    .pco-num {{font-variant-numeric:tabular-nums}}

    /* Responsive */
    @media (max-width: 740px) {{
        .block-container {{padding-left:1rem;padding-right:1rem}}
    }}
    @media (prefers-reduced-motion: reduce) {{
        * {{transition:none!important;animation:none!important;
            scroll-behavior:auto!important}}
    }}
    </style>""",
        unsafe_allow_html=True,
    )


# ── Componentes HTML ─────────────────────────────────────────────────────────
def card(label: str, valor: str, delta: str = "",
         color: str = COLORS["accent"], bg: str = COLORS["card"]) -> str:
    """Tarjeta KPI: etiqueta, valor grande tabular y delta opcional."""
    d = (f"<span style='color:{color};font-size:12px;margin-top:4px;display:block;"
         f"font-weight:600'>{delta}</span>") if delta else ""
    return (
        f"<div class='pco-card' style=\"background:{bg};padding:16px 20px;"
        f"height:100%;position:relative;overflow:hidden\">"
        f"<div style='position:absolute;inset:0 auto auto 0;width:100%;height:2px;"
        f"background:linear-gradient(90deg,{color},transparent 70%)'></div>"
        f"<div style=\"color:{COLORS['muted']};font-size:11px;font-weight:600;"
        f"text-transform:uppercase;letter-spacing:.06em\">{label}</div>"
        f"<div class='pco-num' style=\"color:{COLORS['text']};font-size:28px;"
        f"font-weight:700;margin:6px 0 2px\">{valor}</div>{d}</div>"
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
        f"<div style='display:flex;justify-content:space-between;gap:12px;"
        f"color:{COLORS['muted']};font-size:12.5px;margin-bottom:5px'>"
        f"<span style='font-weight:500'>{label}</span>"
        f"<span class='pco-num' style='color:{COLORS['text']}'>{detalle}</span></div>"
        f"<div style='background:{_GRID};border-radius:6px;height:8px;overflow:hidden'>"
        f"<div style='width:{p:.1f}%;background:{color};"
        f"height:8px;border-radius:6px;transition:width 400ms ease'></div></div></div>"
    )


def badge(texto: str, color: str = COLORS["accent"]) -> str:
    """Etiqueta tipo pill con color de acento."""
    return (
        f"<span style='background:{color}14;color:{color};border:1px solid {color}3D;"
        f"border-radius:20px;padding:2px 10px;font-size:11px;font-weight:600'>"
        f"{texto}</span>"
    )


def pill_estado(texto: str, tipo: str = "ok") -> str:
    """Pill de estado con punto de color (ok=verde, alerta=ámbar, info=azul)."""
    color = {"ok": COLORS["green"], "alerta": COLORS["amber"],
             "info": COLORS["accent"]}.get(tipo, COLORS["muted"])
    return (
        f"<span style='display:inline-flex;align-items:center;gap:6px;"
        f"background:{color}12;color:{color};border:1px solid {color}3D;"
        f"border-radius:20px;padding:2px 10px;font-size:11px;font-weight:600'>"
        f"<svg width='8' height='8' viewBox='0 0 8 8' fill='{color}'>"
        f"<circle cx='4' cy='4' r='4'/></svg>{texto}</span>"
    )


def seccion(titulo: str, subtitulo: str = "") -> str:
    """Encabezado de sección Swiss: título navy y subtítulo gris."""
    sub = (f"<div style='color:{COLORS['muted']};font-size:13px;margin-top:3px'>"
           f"{subtitulo}</div>") if subtitulo else ""
    return (f"<div style='margin:26px 0 14px'>"
            f"<div style='color:{COLORS['navy']};font-size:18px;font-weight:700;"
            f"letter-spacing:-.01em'>{titulo}</div>{sub}</div>")


def titulo_pagina(icon: str, titulo: str, subtitulo: str = "") -> None:
    """Encabezado de página: icono en chip blanco + título grande navy."""
    sub = (f"<div style='color:{COLORS['muted']};font-size:14px;margin-top:3px'>"
           f"{subtitulo}</div>") if subtitulo else ""
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:12px;margin:2px 0 6px'>"
        f"<div class='pco-card' style='border-radius:10px;padding:9px;display:flex'>"
        f"{icono(icon, 22, COLORS['cta'])}</div>"
        f"<div><div style='font-size:26px;font-weight:800;letter-spacing:-.02em;"
        f"color:{COLORS['navy']}'>{titulo}</div>{sub}</div></div>",
        unsafe_allow_html=True,
    )


_CALLOUT = {
    "info":   ("info",           COLORS["accent"]),
    "exito":  ("check-circle",   COLORS["green"]),
    "alerta": ("alert-triangle", COLORS["amber"]),
    "error":  ("alert-triangle", COLORS["red"]),
}


def callout(tipo: str, html: str) -> None:
    """Aviso con icono SVG (info · exito · alerta · error)."""
    icn, color = _CALLOUT.get(tipo, _CALLOUT["info"])
    md(
        f"<div style='display:flex;gap:10px;align-items:flex-start;"
        f"background:{COLORS['card']};border:1px solid {COLORS['border']};"
        f"border-left:3px solid {color};border-radius:10px;"
        f"padding:12px 16px;margin:10px 0'>"
        f"<span style='margin-top:1px'>{icono(icn, 18, color)}</span>"
        f"<div style='font-size:14px;color:{COLORS['text']};line-height:1.55'>"
        f"{html}</div></div>"
    )


def empty_state(titulo: str, detalle: str = "", icn: str = "inbox") -> None:
    """Estado vacío explícito (sin ítems, sin resultados)."""
    d = (f"<div style='color:{COLORS['muted']};font-size:13px;margin-top:5px;"
         f"max-width:430px'>{detalle}</div>") if detalle else ""
    md(
        f"<div style='display:flex;flex-direction:column;align-items:center;"
        f"justify-content:center;text-align:center;background:{COLORS['card']};"
        f"border:1px dashed #CBD2DA;border-radius:12px;"
        f"padding:30px 22px;margin:12px 0'>"
        f"{icono(icn, 28, COLORS['muted'])}"
        f"<div style='font-weight:600;font-size:15px;color:{COLORS['navy']};"
        f"margin-top:10px'>{titulo}</div>{d}</div>"
    )


def md(html: str) -> None:
    """Atajo para renderizar HTML custom."""
    st.markdown(html, unsafe_allow_html=True)
