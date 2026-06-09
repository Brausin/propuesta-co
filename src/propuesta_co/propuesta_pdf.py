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
        self.texto_footer = ""

    def normalize_text(self, txt):
        reemplazos = {
            "—": "-", "–": "-", "‘": "'", "’": "'",
            "“": '"', "”": '"', "…": "...", "·": ".",
            " ": " ", " ": " ",
        }
        for orig, remp in reemplazos.items():
            txt = txt.replace(orig, remp)
        return super().normalize_text(txt)

    def footer(self):
        if not self.texto_footer:
            return
        self.set_y(-15)
        self.set_draw_color(*_GRIS_BORDE)
        self.set_line_width(0.3)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(1.5)
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(*_GRIS_TEXTO)
        self.cell(0, 5, self.texto_footer, align="C")
        self.set_text_color(*_NEGRO)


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

    validez_dias = int(datos.get("validez_dias", 15))

    pdf = PropuestaPDF()
    pdf.texto_footer = (
        f"Propuesta {numero} - valida por {validez_dias} dias - "
        f"{_fecha_larga(fecha)}"
    )
    pdf.add_page()

    # ── ENCABEZADO ───────────────────────────────────────────────────────────
    pdf.set_fill_color(*_ACENTO)
    pdf.rect(0, 0, 210, 6, style="F")
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*_ACENTO_OSC)
    pdf.multi_cell(0, 10, str(datos["titulo_propuesta"]),
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*_GRIS_TEXTO)
    pdf.cell(0, 6, f"Propuesta {numero}  -  {_fecha_larga(fecha)}",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*_NEGRO)
    pdf.ln(3)

    # Bloques «De» (freelancer) y «Para» (cliente), en dos columnas.
    y0 = pdf.get_y()
    col_w, gap = 84, 6

    def _bloque(x: float, titulo: str, lineas: list) -> None:
        pdf.set_xy(x, y0)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*_ACENTO_OSC)
        pdf.cell(col_w, 5, titulo.upper(), new_x=XPos.LEFT, new_y=YPos.NEXT)
        pdf.set_text_color(*_NEGRO)
        for txt, bold in lineas:
            pdf.set_x(x)
            pdf.set_font("Helvetica", "B" if bold else "", 9)
            pdf.multi_cell(col_w, 5.2, txt, new_x=XPos.LEFT, new_y=YPos.NEXT)

    de_lineas = [(str(datos["nombre_freelancer"]), True),
                 (str(datos["titulo_profesional"]), False),
                 (str(datos["email_freelancer"]), False)]
    if datos.get("telefono_freelancer"):
        de_lineas.append((str(datos["telefono_freelancer"]), False))
    para_lineas = [(str(datos["nombre_cliente"]), True)]
    if datos.get("contacto_cliente"):
        para_lineas.append((str(datos["contacto_cliente"]), False))

    _bloque(18, "De", de_lineas)
    y_de = pdf.get_y()
    _bloque(18 + col_w + gap, "Para", para_lineas)
    y_para = pdf.get_y()
    pdf.set_y(max(y_de, y_para) + 5)

    # Descripción del proyecto (opcional).
    if datos.get("descripcion"):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*_ACENTO_OSC)
        pdf.cell(0, 6, "Descripcion del proyecto",
                 new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_text_color(*_NEGRO)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.multi_cell(0, 5.5, str(datos["descripcion"]),
                       new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(2)

    # ── TABLA DE ITEMS ───────────────────────────────────────────────────────
    w_desc, w_cant, w_uni, w_vu, w_sub = 80, 16, 22, 28, 28

    pdf.set_fill_color(*_ACENTO)
    pdf.set_text_color(*_BLANCO)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(w_desc, 8, "  Descripcion", fill=True)
    pdf.cell(w_cant, 8, "Cant.", align="C", fill=True)
    pdf.cell(w_uni, 8, "Unidad", align="C", fill=True)
    pdf.cell(w_vu, 8, "Valor unit.", align="R", fill=True)
    pdf.cell(w_sub, 8, "Subtotal ", align="R", fill=True,
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*_NEGRO)

    for i, item in enumerate(desglose["desglose"]):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(*_GRIS_CLARO)
        y_ini, x_ini = pdf.get_y(), pdf.get_x()
        pdf.set_font("Helvetica", "", 8.5)
        pdf.multi_cell(w_desc, 6, "  " + item["descripcion"], fill=fill,
                       new_x=XPos.RIGHT, new_y=YPos.TOP, max_line_height=5)
        alto = max(6, pdf.get_y() - y_ini)
        pdf.set_xy(x_ini + w_desc, y_ini)
        cantidad = item["cantidad"]
        pdf.cell(w_cant, alto, f"{cantidad:g}", align="C", fill=fill)
        pdf.cell(w_uni, alto, item["unidad"], align="C", fill=fill)
        pdf.cell(w_vu, alto, _fmt_cop(item["valor_unitario_cop"]),
                 align="R", fill=fill)
        pdf.cell(w_sub, alto, _fmt_cop(item["subtotal_cop"]) + " ",
                 align="R", fill=fill, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # Línea de cierre y TOTAL resaltado.
    pdf.set_draw_color(*_GRIS_BORDE)
    pdf.set_line_width(0.3)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(2)
    pdf.set_x(18 + w_desc + w_cant + w_uni)
    pdf.set_fill_color(228, 245, 240)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(w_vu, 9, "TOTAL", align="R", fill=True)
    pdf.set_text_color(*_VERDE)
    pdf.cell(w_sub, 9, _fmt_cop(desglose["subtotal_cop"]) + " ", align="R",
             fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*_NEGRO)
    pdf.ln(3)

    # ── INCLUYE / NO INCLUYE ─────────────────────────────────────────────────
    incluye = datos.get("incluye") or []
    no_incluye = datos.get("no_incluye") or []
    if incluye or no_incluye:
        y0 = pdf.get_y()
        col_w, gap = 84, 6

        def _lista(x: float, titulo: str, elementos: list, color, marca: str):
            pdf.set_xy(x, y0)
            pdf.set_font("Helvetica", "B", 9.5)
            pdf.set_text_color(*_ACENTO_OSC)
            pdf.cell(col_w, 6, titulo, new_x=XPos.LEFT, new_y=YPos.NEXT)
            pdf.set_font("Helvetica", "", 9)
            for elem in elementos:
                pdf.set_x(x)
                pdf.set_text_color(*color)
                pdf.cell(5, 5.4, marca)
                pdf.set_text_color(*_NEGRO)
                pdf.multi_cell(col_w - 5, 5.4, str(elem),
                               new_x=XPos.LEFT, new_y=YPos.NEXT)

        y_fin = y0
        if incluye:
            _lista(18, "Incluye", incluye, _VERDE, "+ ")
            y_fin = max(y_fin, pdf.get_y())
        if no_incluye:
            _lista(18 + col_w + gap, "No incluye", no_incluye, (192, 60, 60), "- ")
            y_fin = max(y_fin, pdf.get_y())
        pdf.set_y(y_fin + 4)

    # ── CONDICIONES ──────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(*_ACENTO_OSC)
    pdf.cell(0, 6, "Condiciones", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*_NEGRO)

    forma_pago = datos.get("forma_de_pago")
    if forma_pago:
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(34, 5.5, "Forma de pago:")
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(0, 5.5, str(forma_pago),
                       new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(34, 5.5, "Validez:")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5.5, f"{validez_dias} dias desde la fecha de emision",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    return bytes(pdf.output())
