"""
main.py — propuesta-co · Generador de propuestas para freelancers colombianos.

App Streamlit con cuatro páginas (tema claro "Minimalism & Swiss",
ui-ux-pro-max — ver app/ui.py y design-system/):

    Generador        — arma y descarga la propuesta en PDF.
    Calculadora      — rangos de tarifa, precio/hora y presupuesto.
    Propuesta en USD — equivalente en dólares con TRM en vivo.
    Plantillas       — catálogo de servicios listos para usar.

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

from propuesta_co.plantillas import listar_plantillas, obtener_plantilla, categorias
from propuesta_co.calculadora import (
    calcular_valor_propuesta,
    calcular_precio_hora_sugerido,
    calcular_valor_proyecto,
    sugerir_tarifa,
    NIVELES,
)
from propuesta_co.propuesta_pdf import generar_propuesta
from propuesta_co.integracion_fco import (
    get_trm,
    calcular_equivalente_usd,
    calcular_bruto_con_retencion,
    resumen_financiero,
)

import ui
from ui import (COLORS as C, card, fila_cards, barra_h, badge, seccion, md,
                icono, pill_estado, titulo_pagina, callout, empty_state)


@st.cache_data(ttl=1800, show_spinner=False)
def _trm_cache() -> float:
    """TRM en vivo con caché de 30 min para no llamar la API en cada rerun."""
    return get_trm()


st.set_page_config(
    page_title="propuesta-co · Propuestas para freelancers",
    page_icon=":material/description:",
    layout="wide",
    initial_sidebar_state="expanded",
)
ui.apply_styles()

PAGINAS = ["Generador", "Calculadora", "Propuesta en USD", "Plantillas"]


# ─────────────────────────────────────────────────────────────────────────────
# PÁGINAS
# ─────────────────────────────────────────────────────────────────────────────
def _datos_freelancer() -> dict:
    """Formulario persistente con los datos del freelancer (session_state)."""
    completos = bool(st.session_state.get("f_nombre"))
    with st.expander("Tus datos (se guardan para todas tus propuestas)",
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
    titulo_pagina("file-text", "Generador de propuestas",
                  "Arma tu propuesta a partir de una plantilla y descárgala en PDF.")

    freelancer = _datos_freelancer()

    # ── 1. Servicio y cliente ────────────────────────────────────────────────
    md(seccion("1. Servicio y cliente", ""))
    plantillas = listar_plantillas()
    claves = [p.clave for p in plantillas]
    nombres = {p.clave: p.nombre for p in plantillas}

    c1, c2 = st.columns(2)
    clave_sel = c1.selectbox("Plantilla de servicio", claves,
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
        st.download_button(
            "Exportar desglose (CSV)",
            data=df_edit.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"desglose_{clave_sel}.csv", mime="text/csv",
        )
    else:
        empty_state(
            "La propuesta no tiene ítems todavía",
            "Agrega al menos una fila con descripción y valor en la tabla "
            "de arriba para ver el total y poder generar el PDF.",
        )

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

    if st.button("Generar propuesta PDF", type="primary"):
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
            try:
                with st.spinner("Generando el PDF de la propuesta..."):
                    pdf_bytes = generar_propuesta(datos)
            except ValueError as exc:
                st.error(f"No se pudo generar la propuesta: {exc}")
            else:
                st.session_state["prop_count"] += 1
                resumen_pdf = calcular_valor_propuesta(items)
                st.session_state.setdefault("historial_propuestas", []).append({
                    "N.º": numero,
                    "Cliente": st.session_state["g_cliente"],
                    "Título": st.session_state["g_titulo"],
                    "Ítems": resumen_pdf["num_items"],
                    "Valor COP": resumen_pdf["subtotal_cop"],
                })
                st.success("Propuesta generada correctamente.")
                st.download_button(
                    "Descargar propuesta", data=pdf_bytes,
                    file_name=f"{numero or 'propuesta'}.pdf", mime="application/pdf",
                )

    # Historial de la sesión: lo que has generado hasta ahora
    historial = st.session_state.get("historial_propuestas", [])
    if historial:
        with st.expander(f"Propuestas generadas en esta sesión ({len(historial)})"):
            df_hist = pd.DataFrame(historial)
            st.dataframe(
                df_hist, width="stretch", hide_index=True,
                column_config={"Valor COP": st.column_config.NumberColumn(
                    format="$%d")},
            )
            st.download_button(
                "Exportar historial (CSV)",
                data=df_hist.to_csv(index=False).encode("utf-8-sig"),
                file_name="propuestas_sesion.csv", mime="text/csv",
            )


_NIVEL_LABEL = {"junior": "Junior", "mid": "Mid / Semi-senior", "senior": "Senior"}


def pagina_calculadora():
    titulo_pagina("calculator", "Calculadora de tarifas",
                  "Cuánto cobrar por hora y por proyecto, sin trabajar gratis.")

    nombres = {p.clave: p.nombre for p in listar_plantillas()}
    cats = list(nombres)

    # ── Rango de tarifa por hora ─────────────────────────────────────────────
    md(seccion("Rango de tarifa por hora", "Referencia de mercado, ajústala a ti"))
    r1, r2 = st.columns(2)
    nivel = r1.selectbox("Nivel de experiencia", list(NIVELES),
                         format_func=lambda n: _NIVEL_LABEL.get(n, n.title()),
                         key="cal_nivel")
    cat = r2.selectbox("Categoría", cats,
                       format_func=lambda k: nombres[k], key="cal_cat")
    try:
        t = sugerir_tarifa(nivel, cat)
    except (KeyError, ValueError) as exc:
        callout("error",
                f"No hay tarifa de referencia para esa combinación ({exc}). "
                "Prueba con otro nivel o categoría.")
    else:
        md(fila_cards([
            card("Tarifa mínima", ui.fmt_cop(t["tarifa_min_cop"]), "por hora",
                 C["muted"]),
            card("Tarifa promedio", ui.fmt_cop(t["tarifa_promedio_cop"]),
                 badge("sugerida", C["accent"]), C["accent"]),
            card("Tarifa máxima", ui.fmt_cop(t["tarifa_max_cop"]), "por hora",
                 C["green"]),
        ]))

    # ── Precio por hora según meta de ingreso ────────────────────────────────
    md(seccion("Precio por hora según tu meta",
               "No todas las horas trabajadas se facturan"))
    m1, m2 = st.columns(2)
    ingreso = m1.number_input("Ingreso mensual deseado (COP)",
                              500_000, 200_000_000, 6_000_000, 100_000,
                              key="cal_ingreso")
    horas_fact = m2.number_input("Horas facturables al mes", 10, 240, 120, 5,
                                 key="cal_horas_fact",
                                 help="De ~160 h laborales al mes, una parte se "
                                      "va en ventas, administración y huecos "
                                      "entre proyectos.")
    ph = calcular_precio_hora_sugerido(ingreso, horas_fact)
    md(fila_cards([
        card("Precio por hora", ui.fmt_cop(ph["precio_hora_redondeado_cop"]),
             badge("redondeado", C["accent"]), C["accent"]),
        card("Exacto", ui.fmt_cop(ph["precio_hora_cop"]), "sin redondear", C["muted"]),
        card("Meta anual", ui.fmt_cop(ph["ingreso_anual_objetivo_cop"]),
             "12 meses", C["green"]),
    ]))

    # ── Presupuesto de proyecto con colchón ──────────────────────────────────
    md(seccion("Presupuesto de proyecto", "Con colchón para imprevistos"))
    p1, p2, p3 = st.columns(3)
    horas_proy = p1.number_input("Horas del proyecto", 1, 5_000, 160, 5,
                                 key="cal_horas_proy")
    tarifa_default = 60_000
    try:
        tarifa_default = int(sugerir_tarifa(nivel, cat)["tarifa_promedio_cop"])
    except Exception:
        pass
    tarifa_proy = p2.number_input("Tarifa por hora (COP)", 0, 1_000_000,
                                  tarifa_default, 5_000, key="cal_tarifa")
    pct = p3.slider("Colchón imprevistos (%)", 0, 40, 15, key="cal_pct")
    vp = calcular_valor_proyecto(horas_proy, tarifa_proy, pct / 100)
    md(fila_cards([
        card("Valor base", ui.fmt_cop(vp["valor_base_cop"]),
             f"{horas_proy:g} h", C["accent"]),
        card("Colchón", ui.fmt_cop(vp["colchon_imprevisto_cop"]),
             f"{pct}%", C["muted"]),
        card("Total a cotizar", ui.fmt_cop(vp["total_cop"]),
             badge("incluye colchón", C["green"]), C["green"]),
    ]))


_PLATAFORMAS = ["wise", "payoneer", "paypal"]


def pagina_usd():
    titulo_pagina("globe", "Propuesta en USD",
                  "Tu propuesta en dólares con la TRM del día.")

    with st.spinner("Consultando la TRM del día..."):
        trm = _trm_cache()

    # ── Equivalente en USD y comisión de plataforma ──────────────────────────
    md(seccion("Tu propuesta en dólares", "Cliente extranjero que paga en USD"))
    u1, u2 = st.columns(2)
    valor_cop = u1.number_input("Valor de la propuesta (COP)",
                                100_000, 1_000_000_000, 5_000_000, 100_000,
                                key="usd_valor")
    plataforma = u2.selectbox("Plataforma de cobro", _PLATAFORMAS,
                              format_func=str.title, key="usd_plat")
    eq = calcular_equivalente_usd(valor_cop, trm)
    res = resumen_financiero(valor_cop, cliente_extranjero=True,
                             plataforma=plataforma, trm=trm)
    md(fila_cards([
        card("Equivalente USD", ui.fmt_usd(eq["valor_usd"]),
             badge(f"TRM {ui.fmt_cop(trm)}", C["accent"]), C["accent"]),
        card(f"Comisión {plataforma.title()}", ui.fmt_usd(res["comision_usd"]),
             f"{res['comision_pct'] * 100:.1f}%", C["muted"]),
        card("Neto USD", ui.fmt_usd(res["neto_usd"]),
             badge("recibes", C["green"]), C["green"]),
        card("Neto en COP", ui.fmt_cop(res["neto_cop"]),
             "a la TRM de hoy", C["green"]),
    ]))
    st.caption("TRM de datos.gov.co (con valor de respaldo sin conexión). "
               "Comisiones aproximadas; varían según el plan y el corredor.")

    # ── Bruto necesario con retención (cliente nacional) ─────────────────────
    md(seccion("¿Y si el cliente es nacional?",
               "Cuánto facturar para recibir un neto, tras retención en la fuente"))
    n1, n2 = st.columns(2)
    neto_deseado = n1.number_input("Neto que quieres recibir (COP)",
                                   100_000, 1_000_000_000, 4_450_000, 50_000,
                                   key="usd_neto")
    pct_ret = n2.number_input("Retención (%)", 0.0, 20.0, 11.0, 0.5,
                              key="usd_ret")
    br = calcular_bruto_con_retencion(neto_deseado, pct_ret / 100)
    md(fila_cards([
        card("Debes facturar", ui.fmt_cop(br["valor_bruto_cop"]),
             badge("bruto", C["accent"]), C["accent"]),
        card("Retención", "- " + ui.fmt_cop(br["valor_retencion_cop"]),
             f"{pct_ret:.0f}%", C["muted"]),
        card("Recibes (neto)", ui.fmt_cop(br["valor_neto_cop"]), "", C["green"]),
    ]))

    # ── Comparación de plataformas ───────────────────────────────────────────
    md(seccion("Comparar plataformas",
               f"Neto en USD para {ui.fmt_cop(valor_cop)} a la TRM de hoy"))
    for plat in _PLATAFORMAS:
        r = resumen_financiero(valor_cop, cliente_extranjero=True,
                               plataforma=plat, trm=trm)
        color = C["green"] if plat == plataforma else "#9AA8B8"
        md(barra_h(plat.title(), r["neto_usd"], eq["valor_usd"], color,
                   ui.fmt_usd(r["neto_usd"])))


def _card_plantilla(p) -> str:
    """Tarjeta HTML de una plantilla con su rango de tarifa e ítems."""
    rango = f"{ui.fmt_cop(p.tarifa_hora_min_cop)} – {ui.fmt_cop(p.tarifa_hora_max_cop)} / h"
    return (
        f"<div class='pco-card' style='padding:16px 18px;min-height:150px'>"
        f"<div style='font-weight:700;font-size:16px;color:{C['navy']}'>{p.nombre}</div>"
        f"<div style='margin:6px 0'>{badge(p.categoria, C['accent'])}</div>"
        f"<div style='color:{C['muted']};font-size:13px;margin:8px 0'>"
        f"{p.descripcion}</div>"
        f"<div class='pco-num' style='font-size:13px;color:{C['green']};"
        f"font-weight:700'>{rango}</div>"
        f"<div style='color:{C['muted']};font-size:12px;margin-top:2px'>"
        f"{len(p.items_default)} ítems pre-cargados</div></div>"
    )


def pagina_plantillas():
    titulo_pagina("layers", "Plantillas de servicio",
                  "Catálogo con tarifas de referencia para el mercado colombiano. "
                  "Usa una como punto de partida.")
    md(pill_estado("Tarifas de referencia estimadas — no oficiales", "alerta"))

    plantillas = listar_plantillas()
    if not plantillas:
        empty_state("No hay plantillas disponibles",
                    "El catálogo de `propuesta_co.plantillas` está vacío.")
        return
    for cat in categorias():
        grupo = [p for p in plantillas if p.categoria == cat]
        md(seccion(cat, f"{len(grupo)} plantilla(s)"))
        cols = st.columns(2)
        for i, p in enumerate(grupo):
            with cols[i % 2]:
                md(_card_plantilla(p))
                if st.button(f"Usar «{p.nombre}»", key=f"use_{p.clave}",
                             width="stretch"):
                    st.session_state["g_plantilla"] = p.clave
                    st.session_state["ir_a"] = "Generador"
                    st.rerun()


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
        "g_plantilla": "desarrollo_web",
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
        md(f"<div style='display:flex;align-items:center;gap:8px;font-size:22px;"
           f"font-weight:800;color:{C['navy']};padding:4px 0 2px'>"
           f"{icono('file-text', 21, C['cta'])}propuesta&#8209;co</div>"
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
