<div align="center">

# 📝 propuesta-co

*Generador de propuestas profesionales para freelancers colombianos.*

[![CI](https://github.com/Brausin/propuesta-co/actions/workflows/ci.yml/badge.svg)](https://github.com/Brausin/propuesta-co/actions/workflows/ci.yml)
![Tests](https://img.shields.io/badge/tests-59%20passing-brightgreen?style=flat-square&logo=pytest)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)
![PDF](https://img.shields.io/badge/propuestas-PDF%20con%20fpdf2-F97316?style=flat-square)

*¿Cuánto cobro la hora? ¿Cuánto vale este proyecto? ¿Qué incluyo y qué no?*

</div>

---

## El problema

El freelancer promedio improvisa sus precios en un Excel o un WhatsApp. El resultado:
subcotiza, olvida el colchón para imprevistos, mezcla la "forma de pago" con las notas
y entrega documentos que no se ven profesionales. **propuesta-co** pone orden:

- **Tarifas con respaldo** — rangos por nivel y categoría, no cifras al azar.
- **Cálculo honesto** — precio por hora a partir de tu meta de ingreso real (no todas
  las horas trabajadas son facturables).
- **Plata en mano** — equivalente en USD con TRM en vivo, comisión de plataforma y
  bruto necesario cuando hay retención en la fuente.
- **Documento serio** — propuesta en PDF imprimible, con tu marca, lista para enviar.

## La app

Interfaz Streamlit con sistema de diseño **Trust & Authority** (tipografía
Poppins + Open Sans, acento azul profesional, CTA naranja, iconos SVG):

| Página | Qué hace |
|--------|----------|
| **Generador** | Arma la propuesta desde una plantilla: ítems editables en tabla, incluye/no-incluye, condiciones y descarga del PDF. Exporta el desglose a CSV y guarda un **historial de la sesión** con su propio exporte. |
| **Calculadora** | Rango de tarifa por nivel y categoría, precio/hora según tu meta de ingreso y presupuesto de proyecto con colchón para imprevistos. |
| **Propuesta en USD** | Equivalente en dólares con TRM del día, comisión por plataforma (Wise/Payoneer/PayPal) y bruto necesario si hay retención. |
| **Plantillas** | Catálogo de 5 servicios con tarifas de referencia, etiquetadas como estimaciones — un clic las carga en el Generador. |

```bash
streamlit run app/main.py
```

## Características de la librería

| Módulo | Qué hace |
| --- | --- |
| `plantillas` | 5 servicios (desarrollo web, ciencia de datos, consultoría, diseño, marketing) con ítems y tarifas de referencia. |
| `calculadora` | Valor de propuesta, precio/hora según meta, presupuesto con colchón y tabla `TARIFAS_REFERENCIA` por nivel. |
| `integracion_fco` | Puente con [factura-co](https://github.com/Brausin/factura-co): TRM en vivo, equivalente en USD, bruto con retención y resumen nacional/extranjero. |
| `propuesta_pdf` | Propuesta profesional en PDF: encabezado, tabla de ítems, incluye/no-incluye y condiciones. |

## Integración con factura-co

`integracion_fco.get_trm()` reutiliza `factura_co.trm_live` si el paquete está
instalado; si no, consulta directamente la API oficial de datos.gov.co. Así
`propuesta-co` aprovecha la TRM ya resuelta por factura-co sin acoplarse a ella:
funciona igual de forma independiente.

```
propuesta-co ──> ¿factura_co instalado? ──sí──> trm_live (3 fuentes + fallback)
                        │
                        no ──> datos.gov.co directo
```

## Instalación

```bash
git clone https://github.com/Brausin/propuesta-co.git
cd propuesta-co
pip install -e ".[dev,app]"
```

## Uso

Como librería:

```python
from propuesta_co.propuesta_pdf import generar_propuesta
from propuesta_co.plantillas import obtener_plantilla

pdf = generar_propuesta({
    "nombre_freelancer": "Ana García",
    "titulo_profesional": "Desarrolladora web",
    "email_freelancer": "ana@ejemplo.co",
    "nombre_cliente": "Tech Corp SAS",
    "titulo_propuesta": "Sitio web corporativo",
    "items": obtener_plantilla("desarrollo_web").items_default,
    "forma_de_pago": "50% anticipo, 50% contra entrega",
})
open("propuesta.pdf", "wb").write(pdf)
```

Como app:

```bash
streamlit run app/main.py
```

Ejemplo ejecutable: [`examples/ejemplo_propuesta.py`](examples/ejemplo_propuesta.py).

## Estructura

```
propuesta-co/
├── src/propuesta_co/
│   ├── plantillas.py        # catálogo de servicios y tarifas de referencia
│   ├── calculadora.py       # tarifas, precio/hora y presupuesto
│   ├── integracion_fco.py   # puente con factura-co (TRM, USD, retención)
│   └── propuesta_pdf.py     # generador de propuestas en PDF
├── app/
│   ├── main.py              # app Streamlit de 4 páginas
│   └── ui.py                # sistema de diseño Trust & Authority
├── tests/                   # 59 pruebas (incluye AppTest de las 4 páginas)
├── examples/ejemplo_propuesta.py
└── pyproject.toml
```

## Pruebas

```bash
pytest -q          # 59 passing
```

La CI corre la batería completa en cada push
([`ci.yml`](.github/workflows/ci.yml)).

## Tarifas: una aclaración

Las tarifas de referencia son **estimaciones orientativas** del mercado freelance
colombiano, no cifras oficiales ni una tarifa mínima legal. La app las etiqueta
como tales. Ajústalas a tu experiencia, al alcance del proyecto y a tu cliente.

## Hermanos de familia

| Proyecto | Qué resuelve |
|----------|--------------|
| [factura-co](https://github.com/Brausin/factura-co) | Cuánto recibes realmente al cobrar en dólares: comisiones, retención, aportes y renta. |
| [colombia-data-insights](https://github.com/Brausin/colombia-data-insights) | TRM, inflación, desempleo y exportaciones de Colombia en dashboard, librería y API. |

## Licencia

MIT — ver [LICENSE](LICENSE).
