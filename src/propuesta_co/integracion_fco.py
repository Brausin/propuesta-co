"""
integracion_fco.py — Puente con factura-co para finanzas en USD y retención.

Una propuesta no termina en el precio: el freelancer necesita saber cuánto
recibe de verdad. Este módulo reutiliza la TRM de factura-co (si está
instalado) y, si no, consulta la fuente oficial directamente, para convertir
a dólares, descontar la comisión de la plataforma de cobro y calcular el bruto
necesario cuando hay retención en la fuente.

Las comisiones de plataforma son **aproximadas**; varían según el plan y el
corredor. Úsalas como referencia, no como cotización exacta.
"""

from __future__ import annotations

from typing import Optional

import requests

# Fuente oficial de la TRM (Superintendencia Financiera vía datos.gov.co).
_DATOS_GOV_TRM = (
    "https://www.datos.gov.co/resource/32sa-8pi3.json"
    "?$limit=1&$order=vigenciadesde%20DESC"
)
# Respaldo conservador si no hay conexión a ninguna fuente. Está marcado como
# estimado para no pasarlo por un dato en vivo.
_TRM_RESPALDO = 4_000.0


def get_trm(verbose: bool = False) -> float:
    """Obtiene la TRM (COP por 1 USD) reutilizando factura-co si está presente.

    Orden de intentos:
        1. ``factura_co.trm_live.get_trm_hoy`` (si el paquete está instalado).
        2. API oficial de datos.gov.co directamente.
        3. Valor de respaldo ``_TRM_RESPALDO`` (estimado).

    Args:
        verbose: Si True, imprime de qué fuente salió la TRM.

    Returns:
        TRM en COP/USD.
    """
    # 1) Puente con factura-co.
    try:
        from factura_co.trm_live import get_trm_hoy

        trm = float(get_trm_hoy(verbose=verbose))
        if 2_000 < trm < 8_000:
            if verbose:
                print(f"TRM vía factura-co: {trm:,.2f}")
            return trm
    except Exception as exc:  # noqa: BLE001 — factura-co es opcional
        if verbose:
            print(f"factura-co no disponible ({exc}); uso fuente directa.")

    # 2) Fuente oficial directa.
    try:
        resp = requests.get(_DATOS_GOV_TRM, timeout=15)
        resp.raise_for_status()
        datos = resp.json()
        if datos and "valor" in datos[0]:
            trm = float(datos[0]["valor"])
            if 2_000 < trm < 8_000:
                if verbose:
                    print(f"TRM vía datos.gov.co: {trm:,.2f}")
                return trm
    except Exception as exc:  # noqa: BLE001 — la red puede fallar
        if verbose:
            print(f"datos.gov.co no disponible ({exc}); uso respaldo.")

    # 3) Respaldo.
    if verbose:
        print(f"TRM de respaldo (estimada): {_TRM_RESPALDO:,.2f}")
    return _TRM_RESPALDO


def calcular_equivalente_usd(valor_cop: float, trm: Optional[float] = None) -> dict:
    """Convierte un valor en pesos a su equivalente en dólares.

    Args:
        valor_cop: Monto en pesos colombianos.
        trm: TRM a usar. Si es None, se obtiene con :func:`get_trm`.

    Returns:
        dict con ``valor_cop``, ``trm`` y ``valor_usd``.

    Raises:
        ValueError: si el valor es negativo o la TRM no es positiva.
    """
    if valor_cop < 0:
        raise ValueError("El valor en pesos no puede ser negativo.")
    if trm is None:
        trm = get_trm()
    if trm <= 0:
        raise ValueError("La TRM debe ser positiva.")

    return {
        "valor_cop": round(valor_cop),
        "trm": round(trm, 2),
        "valor_usd": round(valor_cop / trm, 2),
    }


def calcular_bruto_con_retencion(
    valor_neto_cop: float,
    pct_retencion: float = 0.11,
) -> dict:
    """Calcula cuánto facturar (bruto) para recibir un neto, tras retención.

    Si el cliente practica retención en la fuente, el freelancer recibe menos
    de lo que factura. Para terminar con ``valor_neto_cop`` en el bolsillo hay
    que facturar ``neto / (1 - pct)``.

    Args:
        valor_neto_cop: Neto que se quiere recibir, en pesos.
        pct_retencion: Tarifa de retención como fracción (0.11 = 11%).

    Returns:
        dict con ``valor_neto_cop``, ``pct_retencion``, ``valor_bruto_cop`` y
        ``valor_retencion_cop``.

    Raises:
        ValueError: si el neto es negativo o la retención está fuera de [0, 1).
    """
    if valor_neto_cop < 0:
        raise ValueError("El valor neto no puede ser negativo.")
    if not 0 <= pct_retencion < 1:
        raise ValueError("La retención debe estar en el rango [0, 1).")

    bruto = valor_neto_cop / (1 - pct_retencion)
    retencion = bruto - valor_neto_cop
    return {
        "valor_neto_cop": round(valor_neto_cop),
        "pct_retencion": pct_retencion,
        "valor_bruto_cop": round(bruto),
        "valor_retencion_cop": round(retencion),
    }


# Comisión aproximada al recibir pagos internacionales, como fracción del
# monto. Varía con el plan y el corredor; es una referencia, no una cotización.
_COMISION_PLATAFORMA = {
    "wise": 0.012,
    "payoneer": 0.02,
    "paypal": 0.054,
}


def resumen_financiero(
    valor_cop: float,
    cliente_extranjero: bool = False,
    plataforma: str = "wise",
    trm: Optional[float] = None,
    pct_retencion: float = 0.11,
) -> dict:
    """Resume cuánto recibe el freelancer según el tipo de cliente.

    * Cliente nacional: se descuenta la retención en la fuente.
    * Cliente extranjero: se convierte a USD y se descuenta la comisión de la
      plataforma de cobro; el neto se reexpresa en pesos a la TRM.

    Args:
        valor_cop: Valor de la propuesta en pesos.
        cliente_extranjero: True si el pago llega del exterior en USD.
        plataforma: Plataforma de cobro (``"wise"``, ``"payoneer"``,
            ``"paypal"``). Solo aplica si ``cliente_extranjero``.
        trm: TRM a usar para la conversión. Si None, se obtiene con get_trm.
        pct_retencion: Retención para cliente nacional (fracción).

    Returns:
        dict con el desglose; siempre incluye ``neto_cop``.

    Raises:
        ValueError: si el valor es negativo o la plataforma no se reconoce.
    """
    if valor_cop < 0:
        raise ValueError("El valor de la propuesta no puede ser negativo.")

    resumen = {
        "valor_cop": round(valor_cop),
        "cliente_extranjero": cliente_extranjero,
    }

    if cliente_extranjero:
        plataforma = plataforma.lower()
        if plataforma not in _COMISION_PLATAFORMA:
            validas = ", ".join(sorted(_COMISION_PLATAFORMA))
            raise ValueError(
                f"Plataforma '{plataforma}' no reconocida. Opciones: {validas}."
            )
        eq = calcular_equivalente_usd(valor_cop, trm)
        com_pct = _COMISION_PLATAFORMA[plataforma]
        comision_usd = round(eq["valor_usd"] * com_pct, 2)
        neto_usd = round(eq["valor_usd"] - comision_usd, 2)
        resumen.update({
            "trm": eq["trm"],
            "valor_usd": eq["valor_usd"],
            "plataforma": plataforma,
            "comision_pct": com_pct,
            "comision_usd": comision_usd,
            "neto_usd": neto_usd,
            "neto_cop": round(neto_usd * eq["trm"]),
        })
    else:
        retencion = round(valor_cop * pct_retencion)
        resumen.update({
            "pct_retencion": pct_retencion,
            "valor_retencion_cop": retencion,
            "neto_cop": round(valor_cop - retencion),
        })

    return resumen
