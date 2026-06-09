#!/usr/bin/env python3
"""
ejemplo_propuesta.py — Demo ejecutable de propuesta-co.

Arma una propuesta de desarrollo web a partir de una plantilla, calcula su
valor, muestra el resumen financiero (nacional y con cliente extranjero) y
genera el PDF en disco.

Ejecutar desde la raíz del repo:
    python examples/ejemplo_propuesta.py
"""

from pathlib import Path

from propuesta_co.plantillas import obtener_plantilla
from propuesta_co.calculadora import (
    calcular_valor_propuesta,
    sugerir_tarifa,
    calcular_precio_hora_sugerido,
)
from propuesta_co.integracion_fco import resumen_financiero
from propuesta_co.propuesta_pdf import generar_propuesta


def _cop(v: float) -> str:
    return "$ " + f"{v:,.0f}".replace(",", ".")


def main() -> None:
    plantilla = obtener_plantilla("desarrollo_web")

    # 1) Valor de la propuesta a partir de los ítems de la plantilla.
    valor = calcular_valor_propuesta(plantilla.items_default)
    print(f"Plantilla: {plantilla.nombre}")
    print(f"Ítems: {valor['num_items']} · Valor total: {_cop(valor['subtotal_cop'])}\n")

    # 2) Referencias de tarifa.
    tarifa = sugerir_tarifa("mid", "desarrollo_web")
    print(f"Tarifa sugerida (mid): {_cop(tarifa['tarifa_min_cop'])} – "
          f"{_cop(tarifa['tarifa_max_cop'])} / hora")
    meta = calcular_precio_hora_sugerido(6_000_000, horas_facturables_mes=120)
    print(f"Para ganar {_cop(6_000_000)}/mes facturando 120 h: "
          f"{_cop(meta['precio_hora_redondeado_cop'])} / hora\n")

    # 3) Resumen financiero: cliente nacional vs. extranjero.
    nac = resumen_financiero(valor["subtotal_cop"])
    print(f"Cliente nacional → neto tras retención: {_cop(nac['neto_cop'])}")
    ext = resumen_financiero(valor["subtotal_cop"], cliente_extranjero=True,
                             plataforma="wise")
    print(f"Cliente extranjero (Wise) → neto: {_cop(ext['neto_cop'])} "
          f"(US$ {ext['neto_usd']:,.2f} a TRM {_cop(ext['trm'])})\n")

    # 4) Generar el PDF.
    pdf = generar_propuesta({
        "nombre_freelancer": "Ana García",
        "titulo_profesional": "Desarrolladora web full-stack",
        "email_freelancer": "ana@ejemplo.co",
        "telefono_freelancer": "300 123 4567",
        "nombre_cliente": "Tech Corp SAS",
        "contacto_cliente": "Juan Pérez",
        "titulo_propuesta": "Sitio web corporativo con panel de administración",
        "descripcion": "Diseño y desarrollo de un sitio web responsive con CMS.",
        "items": plantilla.items_default,
        "incluye": ["Código fuente", "Capacitación (2h)", "1 mes de soporte"],
        "no_incluye": ["Dominio y hosting", "Redacción de contenidos"],
        "forma_de_pago": "50% anticipo, 50% contra entrega",
        "validez_dias": 30,
        "numero_propuesta": "PRO-2026-001",
    })
    destino = Path(__file__).resolve().parent / "propuesta_ejemplo.pdf"
    destino.write_bytes(pdf)
    print(f"PDF generado: {destino} ({len(pdf):,} bytes)")


if __name__ == "__main__":
    main()
