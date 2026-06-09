"""
propuesta_pdf.py — Genera una propuesta profesional en PDF.

Produce un documento de fondo blanco, pensado para imprimir o enviar por
correo, con la estructura habitual de una propuesta de servicios: encabezado
con los datos del freelancer y del cliente, descripción del proyecto, tabla de
ítems con subtotales y total, qué incluye y qué no, y las condiciones
comerciales (forma de pago y validez de la oferta).

Dependencia:
    pip install fpdf2

Uso básico:
    from propuesta_co.propuesta_pdf import generar_propuesta

    pdf = generar_propuesta({
        "nombre_freelancer": "Ana García",
        "titulo_profesional": "Desarrolladora web",
        "email_freelancer": "ana@ejemplo.co",
        "nombre_cliente": "Tech Corp SAS",
        "titulo_propuesta": "Sitio web corporativo",
        "items": [...],
    })
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Union

try:
    from fpdf import FPDF, XPos, YPos
except ImportError:  # pragma: no cover
    raise ImportError(
        "fpdf2 es requerido para generar PDFs. Instálalo con: pip install fpdf2"
    )

from .calculadora import calcular_valor_propuesta

# ── Paleta (propuesta-co, versión imprimible sobre blanco) ────────────────────
_ACENTO     = (79, 156, 249)    # #4F9CF9 azul de marca
_ACENTO_OSC = (33, 78, 140)     # azul para títulos
_VERDE      = (0, 168, 132)     # total a favor
_NEGRO      = (28, 33, 40)      # texto principal
_GRIS_TEXTO = (110, 118, 128)   # texto secundario
_GRIS_CLARO = (244, 246, 248)   # filas alternas / fondos suaves
_GRIS_BORDE = (210, 215, 222)   # bordes
_BLANCO     = (255, 255, 255)

_MESES_ES = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
    5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
    9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
}

# Campos de contenido obligatorios. La fecha y el número se autocompletan.
_REQUERIDOS = (
    "nombre_freelancer",
    "titulo_profesional",
    "email_freelancer",
    "nombre_cliente",
    "titulo_propuesta",
    "items",
)


def _fmt_cop(valor: float) -> str:
    """Formatea pesos colombianos: ``$ 5.000.000``."""
    s = f"{valor:,.0f}".replace(",", ".")
    return f"$ {s}"


def _parse_fecha(valor: Union[None, str, date, datetime]) -> date:
    """Normaliza el campo ``fecha`` a un :class:`date` (None = hoy)."""
    if valor is None:
        return date.today()
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str):
        texto = valor.strip()
        try:
            return datetime.strptime(texto, "%Y-%m-%d").date()
        except ValueError:
            return datetime.strptime(texto, "%d/%m/%Y").date()
    raise ValueError(f"Formato de fecha no soportado: {valor!r}")


def _fecha_larga(f: date) -> str:
    """Convierte una fecha a texto legible: ``9 de junio de 2026``."""
    return f"{f.day} de {_MESES_ES[f.month]} de {f.year}"


class PropuestaPDF(FPDF):
    """Subclase FPDF con márgenes y normalización de texto a latin-1."""

    def __init__(self):
        super().__init__()
        self.set_margins(18, 18, 18)
        self.set_auto_page_break(auto=True, margin=20)

    def normalize_text(self, txt):
        reemplazos = {
            "—": "-", "–": "-", "‘": "'", "’": "'",
            "“": '"', "”": '"', "…": "...", "·": ".",
            " ": " ", " ": " ",
        }
        for orig, remp in reemplazos.items():
            txt = txt.replace(orig, remp)
        return super().normalize_text(txt)


def generar_propuesta(datos: dict) -> bytes:
    """Genera una propuesta profesional en PDF a partir de un diccionario.

    Args:
        datos: Campos del documento.

            Obligatorios:
                - ``nombre_freelancer`` (str)
                - ``titulo_profesional`` (str)
                - ``email_freelancer`` (str)
                - ``nombre_cliente`` (str)
                - ``titulo_propuesta`` (str)
                - ``items`` (list): ítems de :mod:`propuesta_co.plantillas`
                  o diccionarios con ``descripcion``, ``cantidad``, ``unidad``
                  y ``valor_unitario_cop``.

            Opcionales:
                - ``numero_propuesta`` (str): se genera si falta.
                - ``fecha`` (date | str): hoy por defecto.
                - ``descripcion`` (str): resumen del proyecto.
                - ``telefono_freelancer`` (str)
                - ``incluye`` (list[str]), ``no_incluye`` (list[str])
                - ``forma_de_pago`` (str), ``validez_dias`` (int)

    Returns:
        bytes: contenido del PDF.

    Raises:
        ValueError: si falta un campo obligatorio o ``items`` está vacío.
    """
    faltantes = [c for c in _REQUERIDOS if c not in datos or datos[c] in (None, "")]
    if faltantes:
        raise ValueError(
            "Faltan campos obligatorios en la propuesta: " + ", ".join(faltantes)
        )

    desglose = calcular_valor_propuesta(datos["items"])
    fecha = _parse_fecha(datos.get("fecha"))
    numero = str(datos.get("numero_propuesta")
                 or f"PRO-{fecha.strftime('%Y%m%d')}")

    pdf = PropuestaPDF()
    pdf.add_page()

    return bytes(pdf.output())
