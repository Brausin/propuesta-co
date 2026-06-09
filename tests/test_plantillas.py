"""Pruebas del catálogo de plantillas de servicio."""

import pytest

from propuesta_co.plantillas import (
    ItemPropuesta,
    PlantillaServicio,
    listar_plantillas,
    obtener_plantilla,
    categorias,
)

CLAVES_ESPERADAS = {
    "desarrollo_web", "ciencia_datos", "consultoria",
    "diseno_grafico", "marketing_digital",
}


def test_listar_devuelve_las_cinco_plantillas():
    plantillas = listar_plantillas()
    assert len(plantillas) == 5
    assert {p.clave for p in plantillas} == CLAVES_ESPERADAS
    assert all(isinstance(p, PlantillaServicio) for p in plantillas)


def test_listar_viene_ordenado_por_nombre():
    nombres = [p.nombre for p in listar_plantillas()]
    assert nombres == sorted(nombres)


@pytest.mark.parametrize("clave", sorted(CLAVES_ESPERADAS))
def test_obtener_plantilla_por_clave(clave):
    p = obtener_plantilla(clave)
    assert p.clave == clave
    assert p.items_default, "La plantilla debe traer ítems por defecto"
    assert p.tarifa_hora_min_cop < p.tarifa_hora_max_cop


def test_obtener_plantilla_invalida_lanza_value_error():
    with pytest.raises(ValueError, match="No existe la plantilla"):
        obtener_plantilla("categoria_invalida")


def test_tarifa_promedio_es_punto_medio():
    p = obtener_plantilla("desarrollo_web")
    esperado = round((p.tarifa_hora_min_cop + p.tarifa_hora_max_cop) / 2)
    assert p.tarifa_hora_promedio_cop == esperado


def test_item_subtotal():
    item = ItemPropuesta("Maquetación", 10, "hora", 70_000)
    assert item.subtotal_cop == 700_000


def test_categorias_unicas_y_ordenadas():
    cats = categorias()
    assert cats == sorted(cats)
    assert len(cats) == len(set(cats))
    assert "Tecnología" in cats
