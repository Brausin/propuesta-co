"""
plantillas.py — Catálogo de servicios con tarifas de referencia para Colombia.

Cada :class:`PlantillaServicio` describe un tipo de servicio freelance
(desarrollo web, ciencia de datos, etc.) con un rango de tarifa por hora y una
lista de ítems típicos pre-cargados que el usuario puede editar al armar su
propuesta.

Las tarifas son **rangos de referencia aproximados** del mercado freelance
colombiano (2024), pensados como guía orientativa para fijar precios. No son
cifras oficiales ni una tarifa mínima legal: el freelancer debe ajustarlas a
su experiencia, al alcance y al cliente.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class ItemPropuesta:
    """Una línea de la propuesta: qué se entrega, cuánto y a qué precio.

    Attributes:
        descripcion: Detalle del entregable o actividad.
        cantidad: Número de unidades (horas, páginas, entregables...).
        unidad: Unidad de medida (``"hora"``, ``"proyecto"``, ``"mes"``...).
        valor_unitario_cop: Valor por unidad en pesos colombianos.
        notas: Aclaración opcional para el cliente.
    """

    descripcion: str
    cantidad: float
    unidad: str
    valor_unitario_cop: float
    notas: str = ""

    @property
    def subtotal_cop(self) -> float:
        """Valor de la línea: ``cantidad * valor_unitario_cop``."""
        return round(self.cantidad * self.valor_unitario_cop)


@dataclass
class PlantillaServicio:
    """Plantilla de un tipo de servicio con tarifas e ítems por defecto.

    Attributes:
        clave: Identificador estable (``"desarrollo_web"``).
        nombre: Nombre legible para mostrar.
        descripcion: Para qué sirve la plantilla.
        categoria: Agrupador (``"Tecnología"``, ``"Creativo"``...).
        tarifa_hora_min_cop: Extremo inferior del rango por hora (COP).
        tarifa_hora_max_cop: Extremo superior del rango por hora (COP).
        items_default: Ítems típicos pre-cargados, editables por el usuario.
    """

    clave: str
    nombre: str
    descripcion: str
    categoria: str
    tarifa_hora_min_cop: int
    tarifa_hora_max_cop: int
    items_default: List[ItemPropuesta] = field(default_factory=list)

    @property
    def tarifa_hora_promedio_cop(self) -> int:
        """Punto medio del rango de tarifa por hora."""
        return round((self.tarifa_hora_min_cop + self.tarifa_hora_max_cop) / 2)


# Registro interno de plantillas, indexado por clave.
_PLANTILLAS: "dict[str, PlantillaServicio]" = {}


def _registrar(plantilla: PlantillaServicio) -> PlantillaServicio:
    """Agrega una plantilla al registro y la devuelve."""
    _PLANTILLAS[plantilla.clave] = plantilla
    return plantilla


# ── Tecnología ────────────────────────────────────────────────────────────────
_registrar(PlantillaServicio(
    clave="desarrollo_web",
    nombre="Desarrollo web",
    descripcion="Sitios y aplicaciones web a la medida: frontend, backend "
                "y despliegue.",
    categoria="Tecnología",
    tarifa_hora_min_cop=60_000,
    tarifa_hora_max_cop=120_000,
    items_default=[
        ItemPropuesta("Diseño UI/UX y prototipo navegable", 24, "hora", 70_000,
                      notas="Wireframes y prototipo aprobado antes de codificar."),
        ItemPropuesta("Maquetación responsive (HTML/CSS)", 32, "hora", 70_000),
        ItemPropuesta("Desarrollo frontend (componentes y vistas)", 48, "hora",
                      85_000),
        ItemPropuesta("Desarrollo backend y base de datos", 40, "hora", 90_000),
        ItemPropuesta("Despliegue, pruebas y puesta en producción", 16, "hora",
                      80_000),
    ],
))

_registrar(PlantillaServicio(
    clave="ciencia_datos",
    nombre="Ciencia de datos",
    descripcion="Análisis, modelos y tableros a partir de los datos del "
                "cliente, con entregables reproducibles.",
    categoria="Tecnología",
    tarifa_hora_min_cop=70_000,
    tarifa_hora_max_cop=150_000,
    items_default=[
        ItemPropuesta("Exploración y limpieza de datos (ETL)", 20, "hora",
                      80_000, notas="Incluye documentación de supuestos."),
        ItemPropuesta("Análisis exploratorio y visualizaciones", 24, "hora",
                      90_000),
        ItemPropuesta("Modelado y validación", 32, "hora", 110_000,
                      notas="Métricas de desempeño acordadas con el cliente."),
        ItemPropuesta("Tablero interactivo de resultados", 20, "hora", 95_000),
        ItemPropuesta("Informe final y transferencia de conocimiento", 12,
                      "hora", 90_000),
    ],
))

# ── Negocios ──────────────────────────────────────────────────────────────────
_registrar(PlantillaServicio(
    clave="consultoria",
    nombre="Consultoría",
    descripcion="Acompañamiento estratégico y diagnóstico con un plan de "
                "acción accionable.",
    categoria="Negocios",
    tarifa_hora_min_cop=80_000,
    tarifa_hora_max_cop=200_000,
    items_default=[
        ItemPropuesta("Diagnóstico inicial y levantamiento", 12, "hora",
                      120_000),
        ItemPropuesta("Sesiones de consultoría", 16, "hora", 150_000,
                      notas="Reuniones de trabajo con el equipo del cliente."),
        ItemPropuesta("Plan de acción y recomendaciones", 10, "hora", 140_000),
        ItemPropuesta("Acompañamiento en la implementación", 8, "hora",
                      130_000, notas="Opcional, por mes."),
    ],
))

# ── Creativo ──────────────────────────────────────────────────────────────────
_registrar(PlantillaServicio(
    clave="diseno_grafico",
    nombre="Diseño gráfico",
    descripcion="Identidad visual y piezas gráficas para marca y campañas.",
    categoria="Creativo",
    tarifa_hora_min_cop=35_000,
    tarifa_hora_max_cop=90_000,
    items_default=[
        ItemPropuesta("Concepto y dirección de arte", 8, "hora", 70_000),
        ItemPropuesta("Diseño de logotipo y variantes", 1, "proyecto",
                      900_000, notas="Incluye 3 propuestas y 2 rondas de ajuste."),
        ItemPropuesta("Manual de marca básico", 1, "proyecto", 700_000),
        ItemPropuesta("Piezas para redes sociales", 10, "pieza", 60_000),
    ],
))

_registrar(PlantillaServicio(
    clave="marketing_digital",
    nombre="Marketing digital",
    descripcion="Estrategia, contenidos y gestión de campañas en canales "
                "digitales.",
    categoria="Creativo",
    tarifa_hora_min_cop=40_000,
    tarifa_hora_max_cop=100_000,
    items_default=[
        ItemPropuesta("Estrategia y plan de contenidos", 12, "hora", 80_000),
        ItemPropuesta("Gestión de redes sociales", 1, "mes", 1_200_000,
                      notas="Calendario, publicación y comunidad."),
        ItemPropuesta("Campaña de pauta (gestión)", 8, "hora", 70_000,
                      notas="No incluye la inversión en pauta."),
        ItemPropuesta("Reporte de métricas mensual", 6, "hora", 65_000),
    ],
))


# ── API pública ─────────────────────────────────────────────────────────────
def listar_plantillas() -> List[PlantillaServicio]:
    """Devuelve todas las plantillas disponibles, ordenadas por nombre."""
    return sorted(_PLANTILLAS.values(), key=lambda p: p.nombre)


def obtener_plantilla(clave: str) -> PlantillaServicio:
    """Devuelve la plantilla con la clave dada.

    Args:
        clave: Identificador de la plantilla (p. ej. ``"desarrollo_web"``).

    Returns:
        La :class:`PlantillaServicio` correspondiente.

    Raises:
        ValueError: si la clave no existe. El mensaje lista las claves válidas.
    """
    try:
        return _PLANTILLAS[clave]
    except KeyError:
        validas = ", ".join(sorted(_PLANTILLAS))
        raise ValueError(
            f"No existe la plantilla '{clave}'. Claves válidas: {validas}."
        )


def categorias() -> List[str]:
    """Devuelve las categorías únicas, ordenadas alfabéticamente."""
    return sorted({p.categoria for p in _PLANTILLAS.values()})
