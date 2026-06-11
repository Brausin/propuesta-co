"""
Pruebas de la app Streamlit (app/main.py) con AppTest.

Recorren las 4 páginas sin levantar servidor y comprueban que no se lanzan
excepciones, que el Generador produce un PDF descargable y que «Usar
plantilla» navega al Generador con la plantilla preseleccionada.
"""

from pathlib import Path

import pytest

apptest = pytest.importorskip("streamlit.testing.v1")
AppTest = apptest.AppTest

APP = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
PAGINAS = ["Generador", "Calculadora", "Propuesta en USD", "Plantillas"]


def test_carga_inicial_sin_excepciones():
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert not at.exception


@pytest.mark.parametrize("pagina", PAGINAS)
def test_cada_pagina_renderiza_sin_excepciones(pagina):
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.session_state["nav"] = pagina
    at.run()
    assert not at.exception, f"{pagina} lanzó: {at.exception}"


def test_generador_produce_pdf_descargable():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.button[0].click().run()  # botón «Generar propuesta PDF»
    assert not at.exception
    assert len(at.get("success")) == 1
    # Al menos la descarga del PDF; además existen exportes CSV
    # (desglose de ítems e historial de la sesión).
    assert len(at.get("download_button")) >= 1


def test_usar_plantilla_navega_al_generador():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.session_state["nav"] = "Plantillas"
    at.run()
    boton = next(b for b in at.button if "Consultor" in b.label)
    boton.click().run()
    assert not at.exception
    assert at.session_state["nav"] == "Generador"
    assert at.session_state["g_plantilla"] == "consultoria"
