"""
calculadora.py — Tarifas y presupuestos para freelancers colombianos.

Funciones puras (sin estado ni IO) para:

* sumar el valor de una propuesta a partir de sus ítems,
* sugerir un precio por hora a partir de un ingreso mensual objetivo,
* presupuestar un proyecto con un colchón para imprevistos,
* consultar rangos de tarifa de referencia por nivel y categoría.

Todos los montos están en pesos colombianos (COP).
"""

from __future__ import annotations

from typing import Iterable, Mapping, Union

from .plantillas import ItemPropuesta

# Un ítem puede llegar como dataclass o como diccionario (p. ej. de un editor).
ItemLike = Union[ItemPropuesta, Mapping[str, object]]


def _subtotal_item(item: ItemLike) -> float:
    """Calcula el subtotal de un ítem, sea dataclass o diccionario."""
    if isinstance(item, ItemPropuesta):
        return item.subtotal_cop
    try:
        cantidad = float(item["cantidad"])
        valor = float(item["valor_unitario_cop"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(
            "Cada ítem necesita 'cantidad' y 'valor_unitario_cop' numéricos."
        ) from exc
    return round(cantidad * valor)


def calcular_valor_propuesta(items: Iterable[ItemLike]) -> dict:
    """Suma el valor de una propuesta y devuelve su desglose.

    Args:
        items: Iterable de :class:`ItemPropuesta` o diccionarios con las
            claves ``descripcion``, ``cantidad``, ``unidad`` y
            ``valor_unitario_cop``.

    Returns:
        dict con ``subtotal_cop``, ``num_items`` y ``desglose`` (lista de
        líneas con su subtotal).

    Raises:
        ValueError: si no hay ítems o alguno es inválido.
    """
    items = list(items)
    if not items:
        raise ValueError("La propuesta debe tener al menos un ítem.")

    desglose = []
    subtotal = 0.0
    for item in items:
        sub = _subtotal_item(item)
        subtotal += sub
        if isinstance(item, ItemPropuesta):
            desglose.append({
                "descripcion": item.descripcion,
                "cantidad": item.cantidad,
                "unidad": item.unidad,
                "valor_unitario_cop": round(item.valor_unitario_cop),
                "subtotal_cop": sub,
            })
        else:
            desglose.append({
                "descripcion": str(item.get("descripcion", "")),
                "cantidad": float(item["cantidad"]),
                "unidad": str(item.get("unidad", "")),
                "valor_unitario_cop": round(float(item["valor_unitario_cop"])),
                "subtotal_cop": sub,
            })

    return {
        "subtotal_cop": round(subtotal),
        "num_items": len(items),
        "desglose": desglose,
    }


def _redondear_a(valor: float, multiplo: int = 1_000) -> int:
    """Redondea ``valor`` al múltiplo más cercano (por defecto, mil pesos)."""
    return int(round(valor / multiplo) * multiplo)


def calcular_precio_hora_sugerido(
    ingreso_mensual_deseado_cop: float,
    horas_facturables_mes: float = 120,
) -> dict:
    """Sugiere un precio por hora para alcanzar un ingreso mensual objetivo.

    Parte de un hecho clave del trabajo independiente: no todas las horas
    trabajadas son facturables (prospección, administración, etc.). Por eso
    el objetivo mensual se divide entre las horas *facturables*, no entre las
    ~160 horas de un mes laboral.

    Args:
        ingreso_mensual_deseado_cop: Ingreso neto que se quiere recibir al mes.
        horas_facturables_mes: Horas realmente cobrables al mes. Default 120
            (≈ 30 h/semana facturables).

    Returns:
        dict con el precio por hora exacto y redondeado, las horas usadas y el
        objetivo anual implícito.

    Raises:
        ValueError: si el ingreso es negativo o las horas no son positivas.
    """
    if ingreso_mensual_deseado_cop < 0:
        raise ValueError("El ingreso mensual deseado no puede ser negativo.")
    if horas_facturables_mes <= 0:
        raise ValueError("Las horas facturables al mes deben ser mayores a 0.")

    precio_hora = ingreso_mensual_deseado_cop / horas_facturables_mes
    return {
        "ingreso_mensual_deseado_cop": round(ingreso_mensual_deseado_cop),
        "horas_facturables_mes": horas_facturables_mes,
        "precio_hora_cop": round(precio_hora),
        "precio_hora_redondeado_cop": _redondear_a(precio_hora, 1_000),
        "ingreso_anual_objetivo_cop": round(ingreso_mensual_deseado_cop * 12),
    }
