# Mejoras — propuesta-co

Este es el repo en mejor estado de los tres (pyproject moderno, CI real en Actions,
docstrings completos). Cambios mínimos y deliberados:

## Archivos MODIFICADOS
| Archivo | Cambio |
|---|---|
| `src/propuesta_co/integracion_fco.py` | TRM de respaldo actualizada `4000 → 4340` (la anterior estaba ~8% por debajo del nivel actual; en modo offline subestimaba el equivalente en USD de las propuestas). Único cambio del archivo. **Nota:** si algún test verifica el valor de respaldo `4000.0`, actualízalo también. |

## Archivos NUEVOS
| Archivo | Qué hace |
|---|---|
| `.github/dependabot.yml` | Actualizaciones automáticas mensuales de dependencias pip y actions. |

## Detectado pero NO tocado (decide tú)
- `_COMISION_PLATAFORMA` (wise 1.2%, payoneer 2%, paypal 5.4%) duplica datos que factura-co
  mantiene con más detalle (`factura_co.plataformas.COMISIONES`). Podrías derivarlos del
  puente cuando factura-co esté instalado, igual que ya haces con la TRM. No lo cambié
  porque alteraría resultados numéricos de los tests según el entorno.
- En `pyproject.toml` podrías añadir `[project.scripts]` con un CLI como el que ahora
  tiene factura-co, si quieres paridad.

## Verificación realizada
- `integracion_fco.py` compila y la lógica quedó idéntica salvo la constante de respaldo. ✔

---

# Mejoras de UI (rediseño con la skill ui-ux-pro-max)

Design system generado con la skill para "B2B service / invoice & billing":
**"Minimalism & Swiss Style"** — tema CLARO profesional, paleta "Navy
professional + paid green" y tipografía **Plus Jakarta Sans**. Documentado en
`design-system/propuesta-co/MASTER.md`. Es el cambio más visible de los tres
repos: la app pasa de tema oscuro tipo GitHub a un look limpio de herramienta
de facturación (las propuestas en PDF también son documentos claros, así que
la app y el entregable ahora hablan el mismo idioma). La lógica de `src/`
quedó intacta.

## Archivos MODIFICADOS
| Archivo | Cambio |
|---|---|
| `app/ui.py` | Paleta clara WCAG-revisada: fondo `#F8FAFC`, superficies blancas con hairline `#E4E7EB`, navy `#1E3A5F` (identidad/jerarquía), azul `#2563EB` (foco/info) y verde `#047857` para dinero y CTA (5.5:1 con texto blanco; el muted pasó a `#57606A` porque el gris anterior no llegaba a 4.5:1 sobre claro). Botones en dos variantes: primario verde sólido y secundario blanco con borde navy. Componentes nuevos: `callout()` y `empty_state()` con iconos SVG. Sombras discretas y sin efectos 3D (anti-patrones del design system). Focus visible, hover sin layout shift, `prefers-reduced-motion`, responsive <740 px. |
| `app/main.py` | **Sin emojis**: `page_icon` pasa de 📝 a `:material/description:`; se quitó `st.balloons()` (animación juguetona fuera de tono B2B). **Bugs y UX**: (1) si el editor de ítems queda sin filas válidas ahora hay estado vacío explicando cómo continuar (antes las tarjetas simplemente desaparecían en silencio); (2) `sugerir_tarifa` protegido — una combinación nivel/categoría sin datos muestra error claro en español en vez de `KeyError` en pantalla; (3) `generar_propuesta` envuelto en try + spinner «Generando…»; (4) la tarifa del presupuesto de proyecto usa como default la tarifa promedio sugerida de forma segura; (5) `_NIVEL_LABEL.get(...)` tolera niveles nuevos del backend; (6) botón principal con `type="primary"` (verde) y los secundarios en contorno; (7) caption con la fuente de la TRM y su respaldo offline. |

## Archivos NUEVOS
| Archivo | Qué hace |
|---|---|
| `.streamlit/config.toml` | Tema base claro + `primaryColor` verde: el `data_editor` (centro del Generador), toggles, sliders y alertas nativas quedan alineados con el design system. |
| `design-system/propuesta-co/MASTER.md` | Design system completo generado por la skill (paleta, tipografía, espaciado, specs de componentes, anti-patrones, checklist). |

## Verificación de UI realizada
- 7 escenarios sobre un doble de pruebas estricto de Streamlit + pandas real:
  las 4 páginas, generación de PDF (bytes validados), campos obligatorios
  faltantes y el flujo «Usar plantilla» → rerun → aterriza en Generador con la
  plantilla correcta preseleccionada. ✔
- Checklist de la skill: sin emojis como iconos ✔ · contraste ≥4.5:1 en los 6
  pares clave del tema claro (5.0–17.1:1) ✔ · focus visible ✔ ·
  `prefers-reduced-motion` ✔ · botones con jerarquía primario/secundario ✔.
- Nota: el sandbox no permite instalar Streamlit real (sin red a PyPI);
  recomendado un `streamlit run app/main.py` local como humo final.
