"""Pruebas de la calculadora de tarifas y presupuestos."""

import pytest

from propuesta_co.calculadora import (
    calcular_valor_propuesta,
    calcular_precio_hora_sugerido,
    calcular_valor_proyecto,
    sugerir_tarifa,
    TARIFAS_REFERENCIA,
    NIVELES,
)
from propuesta_co.plantillas import ItemPropuesta, obtener_plantilla


# ── calcular_valor_propuesta ─────────────────────────────────────────────────

def test_valor_propuesta_suma_items_dataclass():
    items = [
        ItemPropuesta("Diseño", 10, "hora", 70_000),
        ItemPropuesta("Backend", 20, "hora", 90_000),
    ]
    r = calcular_valor_propuesta(items)
    assert r["subtotal_cop"] == 700_000 + 1_800_000
    assert r["num_items"] == 2
    assert r["desglose"][0]["subtotal_cop"] == 700_000


def test_valor_propuesta_acepta_diccionarios():
    items = [{"descripcion": "x", "cantidad": 3, "unidad": "hora",
              "valor_unitario_cop": 50_000}]
    r = calcular_valor_propuesta(items)
    assert r["subtotal_cop"] == 150_000


def test_valor_propuesta_sin_items_lanza_error():
    with pytest.raises(ValueError, match="al menos un ítem"):
        calcular_valor_propuesta([])


def test_valor_propuesta_item_invalido_lanza_error():
    with pytest.raises(ValueError):
        calcular_valor_propuesta([{"descripcion": "x"}])


def test_valor_propuesta_con_plantilla_real():
    r = calcular_valor_propuesta(obtener_plantilla("ciencia_datos").items_default)
    assert r["subtotal_cop"] > 0
    assert r["num_items"] == 5


# ── calcular_precio_hora_sugerido ────────────────────────────────────────────

def test_precio_hora_basico():
    r = calcular_precio_hora_sugerido(6_000_000, horas_facturables_mes=120)
    assert r["precio_hora_cop"] == 50_000
    assert r["ingreso_anual_objetivo_cop"] == 72_000_000


def test_precio_hora_redondea_a_mil():
    r = calcular_precio_hora_sugerido(5_000_000, horas_facturables_mes=120)
    # 41.666,7 → 42.000 redondeado al millar más cercano
    assert r["precio_hora_redondeado_cop"] == 42_000


def test_precio_hora_horas_invalidas():
    with pytest.raises(ValueError):
        calcular_precio_hora_sugerido(5_000_000, horas_facturables_mes=0)


def test_precio_hora_ingreso_negativo():
    with pytest.raises(ValueError):
        calcular_precio_hora_sugerido(-1)


# ── calcular_valor_proyecto ──────────────────────────────────────────────────

def test_valor_proyecto_colchon_por_defecto():
    r = calcular_valor_proyecto(160, 80_000)
    assert r["valor_base_cop"] == 12_800_000
    assert r["colchon_imprevisto_cop"] == 1_920_000  # 15%
    assert r["total_cop"] == 14_720_000


def test_valor_proyecto_sin_colchon():
    r = calcular_valor_proyecto(100, 50_000, pct_imprevisto=0)
    assert r["colchon_imprevisto_cop"] == 0
    assert r["total_cop"] == r["valor_base_cop"] == 5_000_000


def test_valor_proyecto_parametros_negativos():
    with pytest.raises(ValueError):
        calcular_valor_proyecto(-1, 50_000)
    with pytest.raises(ValueError):
        calcular_valor_proyecto(10, -50_000)


# ── sugerir_tarifa / TARIFAS_REFERENCIA ──────────────────────────────────────

def test_sugerir_tarifa_promedio_es_punto_medio():
    r = sugerir_tarifa("mid", "desarrollo_web")
    assert r["tarifa_min_cop"] == 60_000
    assert r["tarifa_max_cop"] == 120_000
    assert r["tarifa_promedio_cop"] == 90_000


def test_sugerir_tarifa_nivel_invalido():
    with pytest.raises(ValueError, match="Nivel"):
        sugerir_tarifa("experto", "desarrollo_web")


def test_sugerir_tarifa_categoria_invalida():
    with pytest.raises(ValueError, match="Categoría"):
        sugerir_tarifa("mid", "no_existe")


def test_tarifas_referencia_consistentes():
    # Todos los niveles cubren las mismas categorías y min < max.
    categorias = {cat for nivel in TARIFAS_REFERENCIA.values() for cat in nivel}
    for nivel in NIVELES:
        assert set(TARIFAS_REFERENCIA[nivel]) == categorias
        for minimo, maximo in TARIFAS_REFERENCIA[nivel].values():
            assert 0 < minimo < maximo


def test_tarifas_suben_con_el_nivel():
    # La tarifa promedio senior supera a la junior en cada categoría.
    for categoria in TARIFAS_REFERENCIA["junior"]:
        jr = sugerir_tarifa("junior", categoria)["tarifa_promedio_cop"]
        sr = sugerir_tarifa("senior", categoria)["tarifa_promedio_cop"]
        assert sr > jr
