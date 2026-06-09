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
from datetime import date
from pathlib import Path

# Permite importar el paquete tanto instalado como desde ./src
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import pandas as pd

from propuesta_co.plantillas import listar_plantillas, obtener_plantilla
from propuesta_co.calculadora import calcular_valor_propuesta
from propuesta_co.propuesta_pdf import generar_propuesta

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


def _df_desde_plantilla(plantilla) -> pd.DataFrame:
    """Construye el DataFrame editable de ítems desde una plantilla."""
    return pd.DataFrame([
        {"Descripción": it.descripcion, "Cantidad": float(it.cantidad),
         "Unidad": it.unidad, "Valor unitario (COP)": float(it.valor_unitario_cop)}
        for it in plantilla.items_default
    ])


def _items_desde_df(df: pd.DataFrame) -> list:
    """Convierte el DataFrame editado en la lista de ítems para el PDF."""
    items = []
    for _, fila in df.iterrows():
        desc = str(fila.get("Descripción", "") or "").strip()
        if not desc:
            continue
        items.append({
            "descripcion": desc,
            "cantidad": float(fila.get("Cantidad") or 0),
            "unidad": str(fila.get("Unidad", "") or ""),
            "valor_unitario_cop": float(fila.get("Valor unitario (COP)") or 0),
        })
    return items


def _lineas(texto: str) -> list:
    """Separa un textarea en líneas no vacías."""
    return [ln.strip() for ln in str(texto).splitlines() if ln.strip()]


def pagina_generador():
    md("<div style='font-size:26px;font-weight:700'>📋 Generador de propuestas</div>")
    md(f"<div style='color:{C['muted']};font-size:14px'>Arma tu propuesta a partir "
       "de una plantilla y descárgala en PDF.</div>")

    freelancer = _datos_freelancer()

    # ── 1. Servicio y cliente ────────────────────────────────────────────────
    md(seccion("1. Servicio y cliente", ""))
    plantillas = listar_plantillas()
    claves = [p.clave for p in plantillas]
    nombres = {p.clave: p.nombre for p in plantillas}
    pre = st.session_state.get("plantilla_pre")
    idx = claves.index(pre) if pre in claves else 0

    c1, c2 = st.columns(2)
    clave_sel = c1.selectbox("Plantilla de servicio", claves, index=idx,
                             format_func=lambda k: nombres[k], key="g_plantilla")
    c2.text_input("Nombre del cliente", key="g_cliente")
    c3, c4 = st.columns(2)
    c3.text_input("Contacto del cliente (opcional)", key="g_contacto")
    numero_sugerido = f"PRO-{date.today().year}-{st.session_state['prop_count']:03d}"
    numero = c4.text_input("N.º de propuesta", numero_sugerido, key="g_numero")

    st.text_input("Título de la propuesta", key="g_titulo")
    st.text_area("Descripción del proyecto", key="g_desc",
                 placeholder="Resumen breve del alcance del proyecto.")

    # ── 2. Ítems (tabla editable) ────────────────────────────────────────────
    md(seccion("2. Ítems de la propuesta",
               "Edita cantidades y valores, o agrega y elimina filas."))
    plantilla = obtener_plantilla(clave_sel)
    df_edit = st.data_editor(
        _df_desde_plantilla(plantilla),
        num_rows="dynamic",
        width="stretch",
        key=f"items_{clave_sel}",
        column_config={
            "Descripción": st.column_config.TextColumn(width="large"),
            "Cantidad": st.column_config.NumberColumn(min_value=0, step=1.0),
            "Unidad": st.column_config.TextColumn(),
            "Valor unitario (COP)": st.column_config.NumberColumn(
                min_value=0, step=10_000, format="$%d"),
        },
    )

    items = _items_desde_df(df_edit)
    if items:
        resumen = calcular_valor_propuesta(items)
        md(fila_cards([
            card("Ítems", str(resumen["num_items"]), "", C["accent"]),
            card("Valor total", ui.fmt_cop(resumen["subtotal_cop"]),
                 badge("antes de impuestos", C["green"]), C["green"]),
        ]))

    # ── 3. Condiciones y generación ──────────────────────────────────────────
    md(seccion("3. Condiciones y generación", ""))
    ci, cn = st.columns(2)
    ci.text_area("Incluye (una línea por ítem)", key="g_incluye",
                 placeholder="Código fuente\nCapacitación\n1 mes de soporte")
    cn.text_area("No incluye (una línea por ítem)", key="g_no_incluye",
                 placeholder="Dominio y hosting\nRedacción de contenidos")
    f1, f2 = st.columns(2)
    f1.text_input("Forma de pago", key="g_forma_pago")
    validez = f2.number_input("Validez (días)", 1, 365, 15, key="g_validez")

    if st.button("📄 Generar propuesta PDF"):
        obligatorios = {
            "Tu nombre": freelancer["nombre_freelancer"],
            "Tu título profesional": freelancer["titulo_profesional"],
            "Tu email": freelancer["email_freelancer"],
            "Nombre del cliente": st.session_state["g_cliente"],
            "Título de la propuesta": st.session_state["g_titulo"],
        }
        faltan = [k for k, v in obligatorios.items() if not str(v).strip()]
        if faltan:
            st.error("Faltan campos obligatorios: " + ", ".join(faltan))
        elif not items:
            st.error("Agrega al menos un ítem a la propuesta.")
        else:
            datos = {
                **freelancer,
                "nombre_cliente": st.session_state["g_cliente"],
                "contacto_cliente": st.session_state["g_contacto"],
                "titulo_propuesta": st.session_state["g_titulo"],
                "descripcion": st.session_state["g_desc"],
                "items": items,
                "numero_propuesta": numero,
                "fecha": date.today(),
                "incluye": _lineas(st.session_state["g_incluye"]),
                "no_incluye": _lineas(st.session_state["g_no_incluye"]),
                "forma_de_pago": st.session_state["g_forma_pago"],
                "validez_dias": int(validez),
            }
            pdf_bytes = generar_propuesta(datos)
            st.session_state["prop_count"] += 1
            st.success("Propuesta generada correctamente.")
            st.balloons()
            st.download_button(
                "⬇️ Descargar propuesta", data=pdf_bytes,
                file_name=f"{numero or 'propuesta'}.pdf", mime="application/pdf",
            )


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
        "g_cliente": "Tech Corp SAS",
        "g_contacto": "",
        "g_titulo": "Sitio web corporativo",
        "g_desc": "",
        "g_forma_pago": "50% anticipo, 50% contra entrega",
        "g_incluye": "",
        "g_no_incluye": "",
        "prop_count": 1,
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
