"""Pruebas del generador de propuestas en PDF."""

import pytest

from propuesta_co.propuesta_pdf import generar_propuesta, _parse_fecha, _fmt_cop
from propuesta_co.plantillas import ItemPropuesta, obtener_plantilla
from datetime import date


def _datos(**extra):
    base = {
        "nombre_freelancer": "Ana García",
        "titulo_profesional": "Desarrolladora web",
        "email_freelancer": "ana@ejemplo.co",
        "nombre_cliente": "Tech Corp SAS",
        "titulo_propuesta": "Sitio web corporativo",
        "items": [ItemPropuesta("Desarrollo", 40, "hora", 80_000)],
    }
    base.update(extra)
    return base


# ── Generación básica ────────────────────────────────────────────────────────

def test_genera_pdf_valido_solo_con_obligatorios():
    pdf = generar_propuesta(_datos())
    assert isinstance(pdf, (bytes, bytearray))
    assert pdf[:4] == b"%PDF"
    assert len(pdf) > 1000


def test_genera_pdf_con_multiples_items():
    pdf = generar_propuesta(_datos(
        items=obtener_plantilla("desarrollo_web").items_default))
    assert pdf[:4] == b"%PDF"


def test_genera_pdf_con_items_como_diccionarios():
    items = [{"descripcion": "Diseño", "cantidad": 10, "unidad": "hora",
              "valor_unitario_cop": 70_000}]
    pdf = generar_propuesta(_datos(items=items))
    assert pdf[:4] == b"%PDF"


def test_genera_pdf_con_todos_los_opcionales():
    pdf = generar_propuesta(_datos(
        numero_propuesta="PRO-2026-001",
        fecha="2026-06-09",
        descripcion="Proyecto completo de desarrollo web.",
        telefono_freelancer="300 123 4567",
        contacto_cliente="Juan Pérez",
        incluye=["Código fuente", "Soporte 1 mes"],
        no_incluye=["Hosting", "Dominio"],
        forma_de_pago="50% anticipo, 50% contra entrega",
        validez_dias=30,
    ))
    assert pdf[:4] == b"%PDF"


# ── Validaciones ─────────────────────────────────────────────────────────────

@pytest.mark.parametrize("campo", [
    "nombre_freelancer", "titulo_profesional", "email_freelancer",
    "nombre_cliente", "titulo_propuesta", "items",
])
def test_falta_obligatorio_lanza_error(campo):
    datos = _datos()
    del datos[campo]
    with pytest.raises(ValueError, match="obligatorios"):
        generar_propuesta(datos)


def test_items_vacios_lanza_error():
    with pytest.raises(ValueError):
        generar_propuesta(_datos(items=[]))


# ── Helpers ──────────────────────────────────────────────────────────────────

def test_fmt_cop_usa_separador_de_miles():
    assert _fmt_cop(5_000_000) == "$ 5.000.000"


def test_parse_fecha_formatos():
    assert _parse_fecha(None) == date.today()
    assert _parse_fecha("2026-06-09") == date(2026, 6, 9)
    assert _parse_fecha("09/06/2026") == date(2026, 6, 9)
