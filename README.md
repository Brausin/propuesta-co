# propuesta-co

[![CI](https://github.com/Brausin/propuesta-co/actions/workflows/ci.yml/badge.svg)](https://github.com/Brausin/propuesta-co/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: dark finance](https://img.shields.io/badge/UI-streamlit-4F9CF9.svg)](https://streamlit.io/)

**Generador de propuestas profesionales para freelancers colombianos.**

Cotizar es una de las partes más difíciles de trabajar por cuenta propia: ¿cuánto
cobro la hora?, ¿cuánto vale este proyecto?, ¿qué incluyo y qué no?, y si el cliente
paga en dólares, ¿cuánto me queda después de la comisión? **propuesta-co** responde
esas preguntas y arma una propuesta lista para enviar, con tarifas de referencia del
mercado colombiano.

---

## El problema

El freelancer promedio improvisa sus precios en un Excel o un WhatsApp. El resultado:
subcotiza, olvida el colchón para imprevistos, mezcla la "forma de pago" con las notas
y entrega documentos que no se ven profesionales. Esta herramienta pone orden:

- **Tarifas con respaldo** — rangos por nivel y categoría, no cifras al azar.
- **Cálculo honesto** — precio por hora a partir de tu meta de ingreso real (no todas
  las horas trabajadas son facturables).
- **Plata en mano** — equivalente en USD con TRM en vivo, comisión de plataforma y
  bruto necesario cuando hay retención en la fuente.
- **Documento serio** — PDF de fondo blanco, imprimible, con tu marca.

## Características

| Módulo | Qué hace |
| --- | --- |
| `plantillas` | 5 servicios (desarrollo web, ciencia de datos, consultoría, diseño, marketing) con ítems y tarifas de referencia 2024. |
| `calculadora` | Valor de propuesta, precio/hora según meta, presupuesto con colchón del 15% y tabla `TARIFAS_REFERENCIA` por nivel. |
| `integracion_fco` | Puente con [factura-co](https://github.com/Brausin/factura-co): TRM en vivo, equivalente en USD, bruto con retención y resumen nacional/extranjero. |
| `propuesta_pdf` | Propuesta profesional en PDF: encabezado, tabla de ítems, incluye/no-incluye y condiciones. |
| `app/` | App Streamlit de 4 páginas: Generador, Calculadora, Propuesta en USD y Plantillas. |

## Integración con factura-co

`integracion_fco.get_trm()` reutiliza `factura_co.trm_live` si el paquete está
instalado; si no, consulta directamente la API oficial de datos.gov.co. Así
`propuesta-co` aprovecha la TRM ya resuelta por factura-co sin acoplarse a ella:
funciona igual de forma independiente.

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
│   └── ui.py                # sistema de diseño (paleta azul)
├── tests/                   # pruebas (incluye AppTest de la app)
├── examples/ejemplo_propuesta.py
└── pyproject.toml
```

## Pruebas

```bash
pytest -q
```

## Tarifas: una aclaración

Las tarifas de referencia son **estimaciones orientativas** del mercado freelance
colombiano (2024), no cifras oficiales ni una tarifa mínima legal. Ajústalas a tu
experiencia, al alcance del proyecto y a tu cliente.

## Licencia

MIT — ver [LICENSE](LICENSE).
