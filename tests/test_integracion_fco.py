"""Pruebas de la integración con factura-co (TRM, USD, retención)."""

import pytest

from propuesta_co.integracion_fco import (
    get_trm,
    calcular_equivalente_usd,
    calcular_bruto_con_retencion,
    resumen_financiero,
)


# ── get_trm ──────────────────────────────────────────────────────────────────

def test_get_trm_devuelve_valor_plausible():
    # Siempre devuelve un valor: fuente en vivo o respaldo estimado.
    trm = get_trm()
    assert isinstance(trm, float)
    assert 2_000 < trm < 8_000


# ── calcular_equivalente_usd ─────────────────────────────────────────────────

def test_equivalente_usd_con_trm_explicita():
    r = calcular_equivalente_usd(4_000_000, trm=4_000)
    assert r["valor_usd"] == 1_000.0
    assert r["trm"] == 4_000


def test_equivalente_usd_valor_negativo():
    with pytest.raises(ValueError):
        calcular_equivalente_usd(-1, trm=4_000)


def test_equivalente_usd_trm_invalida():
    with pytest.raises(ValueError):
        calcular_equivalente_usd(1_000, trm=0)


# ── calcular_bruto_con_retencion ─────────────────────────────────────────────

def test_bruto_con_retencion_11_pct():
    r = calcular_bruto_con_retencion(4_450_000, 0.11)
    assert r["valor_bruto_cop"] == 5_000_000
    assert r["valor_retencion_cop"] == 550_000


def test_bruto_sin_retencion_iguala_neto():
    r = calcular_bruto_con_retencion(3_000_000, 0.0)
    assert r["valor_bruto_cop"] == 3_000_000
    assert r["valor_retencion_cop"] == 0


def test_bruto_retencion_fuera_de_rango():
    with pytest.raises(ValueError):
        calcular_bruto_con_retencion(1_000_000, 1.0)
    with pytest.raises(ValueError):
        calcular_bruto_con_retencion(1_000_000, -0.1)


# ── resumen_financiero ───────────────────────────────────────────────────────

def test_resumen_nacional_descuenta_retencion():
    r = resumen_financiero(5_000_000)
    assert r["cliente_extranjero"] is False
    assert r["valor_retencion_cop"] == 550_000
    assert r["neto_cop"] == 4_450_000


def test_resumen_extranjero_descuenta_comision():
    r = resumen_financiero(4_000_000, cliente_extranjero=True,
                           plataforma="wise", trm=4_000)
    assert r["valor_usd"] == 1_000.0
    assert r["comision_usd"] == 12.0  # 1.2% de 1000
    assert r["neto_usd"] == 988.0
    assert r["neto_cop"] == 3_952_000


def test_resumen_plataforma_invalida():
    with pytest.raises(ValueError, match="no reconocida"):
        resumen_financiero(1_000_000, cliente_extranjero=True, plataforma="zelle")


def test_resumen_valor_negativo():
    with pytest.raises(ValueError):
        resumen_financiero(-1)
