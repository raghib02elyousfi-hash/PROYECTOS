# Simulación de Empresa (V1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the infrastructure (state file, dashboard generator, event catalog, game-master instructions) that lets Claude run the construction-company learning simulation as a turn-based, conversation-driven campaign that persists between sessions.

**Architecture:** A single JSON file (`simulacion/estado/partida.json`) is the source of truth for the game's numbers. A small Python script reads it and renders an HTML dashboard. A markdown event catalog gives the narrator realistic seeds to draw on. `CLAUDE.md` at the repo root carries the turn-by-turn rules so any future session (including this one, resumed later) picks up the campaign consistently.

**Tech Stack:** Python 3 (stdlib only) for the dashboard generator, pytest for its tests, plain JSON/Markdown for state and content. No build step, no external services.

**Spec:** `docs/superpowers/specs/2026-11-29-simulacion-empresa-design.md`

## Global Constraints

- País de referencia: España (normativa de autónomos/sociedades, fiscal y laboral española).
- Las cifras de dinero de partida son **aproximadas**, nunca los datos reales de Raghib.
- El estado de la partida vive en archivos del repositorio, no solo en la conversación.
- No hay "fin de partida" ni condición de victoria; el fracaso empresarial se narra como consecuencia, no como game over.
- Los compromisos de tiempo (trabajo, atletismo) solo cambian cuando el jugador los decide y los narra; la única excepción es la fecha de fin del máster, que es fija y pasa sola cuando el calendario simulado la alcanza.
- Esta V1 no construye un segundo sector/negocio; el esquema de estado debe poder extenderse a ello más adelante, pero no se implementa ahora.

## Review Focus

- `dinero_disponible` negativo (tras un impago o deuda que supera los ahorros) — el panel debe mostrarlo con su signo, sin fallar ni ocultarlo.
- `empresa` con `estado: "cerrada"` tras un fracaso (no es `None`, pero tampoco una empresa activa) — el panel debe reflejar que hubo una empresa y que cerró, no tratarlo como si nunca hubiera existido.
- `historial_eventos` con muchas entradas en una partida avanzada — el panel no debe fallar ni crecer sin límite; debe mostrar solo las últimas entradas.
- Un campo requerido ausente en `partida.json` (estado corrupto o editado a mano) — debe fallar con un mensaje claro que nombre el campo, no con un traceback críptico.
- `master.fecha_fin` anterior o igual a `calendario.fecha_simulada` (el máster ya terminó pero el dato no se ha "limpiado") — el panel debe representarlo como finalizado, no mostrar una fecha pasada como si fuera futura.

---

## Esquema de estado (fijado por este plan, usado en todas las tareas)

```json
{
  "calendario": { "fecha_simulada": "2027-01-04", "semana_numero": 1 },
  "economia": {
    "dinero_disponible": 4000,
    "deudas": 0,
    "ingresos_mensuales": [
      { "fuente": "Nippon Express", "importe": 1500 },
      { "fuente": "Coordinación atletismo", "importe": 250 }
    ],
    "gastos_mensuales": 1100
  },
  "tiempo": {
    "horas_libres_semana": 10,
    "trabajo": { "empresa": "Nippon Express", "puesto": "Team leader", "horas_semana": 40, "estado": "activo" },
    "master": { "nombre": "Máster en Prevención de Riesgos Laborales", "fecha_fin": "2027-09-30", "horas_semana": 6 },
    "atletismo": { "rol": "Coordinación y entrenamientos", "horas_semana": 6 }
  },
  "personal": {
    "energia": 70,
    "estres": 30,
    "reputacion_construccion": 0,
    "contactos": [],
    "formacion": [
      "Grado en Relaciones Laborales y Recursos Humanos",
      "Máster en Prevención de Riesgos Laborales (en curso)"
    ],
    "conocimiento_construccion": "nulo"
  },
  "empresa": null,
  "historial_eventos": []
}
```

Forma futura de `empresa` cuando exista (no se crea en V1, pero el generador debe soportarla — ver Tarea 2):

```json
{
  "estado": "activa",
  "forma_legal": "autónomo",
  "proyectos": [],
  "empleados": [],
  "cuentas": { "caja": 0, "deudas": 0 }
}
```

`estado` puede valer `"activa"` o `"cerrada"`.

---

### Tarea 1: Esquema y estado inicial de la partida

**Files:**
- Create: `simulacion/estado/partida.json`
- Create: `simulacion/estado/README.md`

**Interfaces:**
- Produces: el archivo `simulacion/estado/partida.json` con exactamente las claves de nivel superior `calendario`, `economia`, `tiempo`, `personal`, `empresa`, `historial_eventos`, y los valores del esquema fijado arriba. `simulacion/estado/README.md` documenta cada campo y la forma futura de `empresa` (`activa` / `cerrada`), para que la Tarea 2 escriba sus pruebas contra ella.

- [ ] **Step 1: Crear `simulacion/estado/partida.json` con el contenido exacto del esquema fijado arriba.**

- [ ] **Step 2: Escribir `simulacion/estado/README.md` documentando cada campo de nivel superior (tipo, significado) y la forma futura del objeto `empresa` (incluyendo `estado: "activa"|"cerrada"`), copiando el bloque de "Forma futura de `empresa`" de este plan.**

- [ ] **Step 3: Verificar que el JSON es válido y tiene las claves requeridas**

Run: `python3 -c "import json; d=json.load(open('simulacion/estado/partida.json')); assert set(d.keys())=={'calendario','economia','tiempo','personal','empresa','historial_eventos'}; print('OK')"`
Expected: `OK`

- [ ] **Step 4: Commit**

```bash
git add simulacion/estado/partida.json simulacion/estado/README.md
git commit -m "feat: add initial game state and schema docs"
```

---

### Tarea 2: Generador del panel visual (dashboard)

**Files:**
- Create: `simulacion/motor/generar_dashboard.py`
- Create: `simulacion/motor/tests/test_generar_dashboard.py`
- Create: `simulacion/motor/tests/__init__.py` (vacío, para que pytest resuelva el paquete)
- Create: `simulacion/motor/__init__.py` (vacío)
- Create: `simulacion/__init__.py` (vacío)
- Create: `.gitignore` (añadir `__pycache__/`)

**Interfaces:**
- Consumes: el esquema de estado de la Tarea 1 (`simulacion/estado/README.md` y el JSON de ejemplo de este plan).
- Produces: `generar_dashboard_html(estado: dict) -> str` y `main() -> None` en `simulacion/motor/generar_dashboard.py`. `main()` lee `simulacion/estado/partida.json` y escribe `simulacion/dashboard.html`. Tarea 4 referenciará el comando `python3 simulacion/motor/generar_dashboard.py` para regenerar el panel cada turno.

- [ ] **Step 1: Escribir las pruebas que fallan en `simulacion/motor/tests/test_generar_dashboard.py`**

```python
import pytest
from simulacion.motor.generar_dashboard import generar_dashboard_html


def estado_base():
    return {
        "calendario": {"fecha_simulada": "2027-01-04", "semana_numero": 1},
        "economia": {"dinero_disponible": 4321, "deudas": 0, "ingresos_mensuales": [], "gastos_mensuales": 1100},
        "tiempo": {
            "horas_libres_semana": 10,
            "trabajo": {"empresa": "Nippon Express", "puesto": "Team leader", "horas_semana": 40, "estado": "activo"},
            "master": {"nombre": "Máster en PRL", "fecha_fin": "2027-09-30", "horas_semana": 6},
            "atletismo": {"rol": "Coordinación", "horas_semana": 6},
        },
        "personal": {"energia": 70, "estres": 30, "reputacion_construccion": 0, "contactos": [], "formacion": [], "conocimiento_construccion": "nulo"},
        "empresa": None,
        "historial_eventos": [],
    }


def test_incluye_dinero_disponible_positivo():
    estado = estado_base()
    estado["economia"]["dinero_disponible"] = 4321
    html = generar_dashboard_html(estado)
    assert "4321" in html


def test_incluye_dinero_disponible_negativo():
    estado = estado_base()
    estado["economia"]["dinero_disponible"] = -350
    html = generar_dashboard_html(estado)
    assert "-350" in html


def test_incluye_fecha_y_semana():
    estado = estado_base()
    estado["calendario"] = {"fecha_simulada": "2027-03-15", "semana_numero": 11}
    html = generar_dashboard_html(estado)
    assert "2027-03-15" in html
    assert "Semana 11" in html


def test_empresa_none_indica_que_no_hay_empresa_todavia():
    estado = estado_base()
    estado["empresa"] = None
    html = generar_dashboard_html(estado)
    assert "Sin empresa todavía" in html


def test_empresa_cerrada_se_muestra_como_cerrada():
    estado = estado_base()
    estado["empresa"] = {"estado": "cerrada", "forma_legal": "autónomo", "proyectos": [], "empleados": [], "cuentas": {"caja": 0, "deudas": 500}}
    html = generar_dashboard_html(estado)
    assert "Empresa cerrada" in html


def test_historial_largo_muestra_solo_ultimos_5():
    estado = estado_base()
    estado["historial_eventos"] = [{"semana": i, "resumen": f"Evento {i}"} for i in range(1, 9)]
    html = generar_dashboard_html(estado)
    assert "Evento 1" not in html
    assert "Evento 4" in html
    assert "Evento 8" in html


def test_master_fecha_fin_pasada_se_muestra_como_finalizado():
    estado = estado_base()
    estado["calendario"] = {"fecha_simulada": "2027-10-01", "semana_numero": 40}
    estado["tiempo"]["master"]["fecha_fin"] = "2027-09-30"
    html = generar_dashboard_html(estado)
    assert "Máster finalizado" in html


def test_falta_campo_requerido_lanza_valueerror():
    estado = estado_base()
    del estado["economia"]
    with pytest.raises(ValueError) as exc_info:
        generar_dashboard_html(estado)
    assert "economia" in str(exc_info.value)
```

- [ ] **Step 2: Ejecutar las pruebas y comprobar que fallan**

Run: `python3 -m pytest simulacion/motor/tests/test_generar_dashboard.py -v`
Expected: FAIL con `ModuleNotFoundError` o `ImportError` (el módulo `generar_dashboard` todavía no existe)

- [ ] **Step 3: Implementar `generar_dashboard_html(estado: dict) -> str` y `main() -> None` en `simulacion/motor/generar_dashboard.py`**

`generar_dashboard_html` debe:
- Validar al inicio que `estado` contiene las claves `calendario`, `economia`, `tiempo`, `personal`, `empresa`, `historial_eventos`; si falta alguna, lanzar `ValueError(f"Falta el campo requerido: {clave}")`.
- Incluir en el HTML el dinero disponible (con su signo si es negativo), la fecha simulada y el texto literal `f"Semana {numero}"`.
- Si `empresa` es `None`, incluir el texto literal `"Sin empresa todavía"`. Si `empresa["estado"] == "cerrada"`, incluir el texto literal `"Empresa cerrada"`.
- Mostrar solo las últimas 5 entradas de `historial_eventos` (si hay más, las más antiguas no aparecen).
- Si `tiempo["master"]["fecha_fin"] <= calendario["fecha_simulada"]` (comparación de strings `YYYY-MM-DD`, válida porque el formato es fijo), mostrar el texto literal `"Máster finalizado"` en lugar de la fecha.

`main()` debe leer `simulacion/estado/partida.json` (ruta relativa a este archivo: `Path(__file__).parent.parent / "estado" / "partida.json"`), generar el HTML con `generar_dashboard_html`, y escribirlo en `simulacion/dashboard.html` (`Path(__file__).parent.parent / "dashboard.html"`).

- [ ] **Step 4: Ejecutar las pruebas y comprobar que pasan**

Run: `python3 -m pytest simulacion/motor/tests/test_generar_dashboard.py -v`
Expected: 8 passed

- [ ] **Step 5: Ejecutar el generador de verdad contra el estado inicial de la Tarea 1**

Run: `python3 simulacion/motor/generar_dashboard.py`
Expected: se crea `simulacion/dashboard.html` sin errores (exit code 0)

- [ ] **Step 6: Commit**

```bash
git add simulacion/motor/ simulacion/dashboard.html simulacion/__init__.py .gitignore
git commit -m "feat: add dashboard generator with tests"
```

---

### Tarea 3: Catálogo inicial de eventos realistas

**Files:**
- Create: `simulacion/eventos/catalogo.md`

**Interfaces:**
- Produces: `simulacion/eventos/catalogo.md`, referenciado desde `CLAUDE.md` (Tarea 4) como fuente de inspiración narrativa.

- [ ] **Step 1: Escribir `simulacion/eventos/catalogo.md` con al menos estas secciones y un mínimo de entradas cada una (formato lista `- `):**

- `## Fase previa a la empresa` (mínimo 5 entradas): investigación de mercado y competencia local, elegir entre autónomo y sociedad limitada, opciones de financiación inicial (ahorros, préstamo ICO, familia), encontrar y convencer al primer cliente, trámites de alta (Hacienda, Seguridad Social, licencia de actividad).
- `## Fase operativa — Presupuestos y obras` (mínimo 3 entradas): presupuestar una obra por error de cálculo de materiales, competir contra una oferta más barata de otra empresa, un cliente que pide cambios a mitad de obra sin querer pagar de más.
- `## Fase operativa — Contratación y personal` (mínimo 3 entradas): contratar al primer oficial/autónomo colaborador, un trabajador que se da de baja por accidente (relevante por su formación en PRL), gestionar un subcontratista que no cumple plazos.
- `## Fase operativa — Facturación y fiscalidad` (mínimo 2 entradas): IVA e IRPF trimestral como autónomo, un cliente que retrasa el pago de una factura.
- `## Fase operativa — Imprevistos` (mínimo 3 entradas): retraso por mal tiempo o falta de materiales, sobrecoste imprevisto (ej. encontrar algo al excavar), inspección de obra o de Seguridad Social.

Cada entrada: una frase o dos describiendo la situación, en un tono de "esto es lo que de verdad le pasa a una constructora pequeña en España", sin resolverla (la resolución la narra Claude en el turno usándola como semilla, no como guion fijo).

- [ ] **Step 2: Verificar la estructura y el número mínimo de entradas**

Run: `grep -c '^- ' simulacion/eventos/catalogo.md`
Expected: un número mayor o igual a 16

Run: `grep -E '^## ' simulacion/eventos/catalogo.md`
Expected: aparecen las 5 cabeceras listadas arriba, en ese orden

- [ ] **Step 3: Commit**

```bash
git add simulacion/eventos/catalogo.md
git commit -m "feat: add initial catalog of realistic construction-business events"
```

---

### Tarea 4: Instrucciones del director de juego y guía rápida

**Files:**
- Create: `CLAUDE.md`
- Create: `COMO_EMPEZAR.md`

**Interfaces:**
- Consumes: el archivo de estado y su esquema (Tarea 1), el comando del generador (Tarea 2), el catálogo (Tarea 3).
- Produces: `CLAUDE.md` en la raíz del repositorio (se carga automáticamente al abrir este proyecto en Claude Code) y `COMO_EMPEZAR.md` dirigido a Raghib.

- [ ] **Step 1: Escribir `CLAUDE.md` en la raíz del repositorio con, como mínimo, estas cabeceras `##` y su contenido:**

- `## Qué es esto` — una frase remitiendo a `docs/superpowers/specs/2026-11-29-simulacion-empresa-design.md` para el contexto completo.
- `## Antes de narrar un turno` — leer `simulacion/estado/partida.json` para saber dónde está la partida.
- `## Cómo narrar un turno` — actuar como director de juego: narrar la(s) semana(s) que correspondan, apoyarse en `simulacion/eventos/catalogo.md` como inspiración (no como guion fijo ni obligatorio), plantear las decisiones relevantes y esperar la respuesta de Raghib antes de avanzar. Mantener el tono realista pero dejar claro cuando algo legal/fiscal relevante aparezca que esto es una simulación formativa, no un sustituto de un gestor, abogado o asesor fiscal real.
- `## Qué cambiar en partida.json y qué no` — actualizar dinero, calendario, energía/estrés, empresa e historial según lo decidido en el turno; la fecha de fin del máster libera horas sola cuando `calendario.fecha_simulada` la alcanza; cualquier otro cambio de trabajo, horario o dedicación al atletismo solo se aplica si Raghib lo decide y lo cuenta explícitamente, nunca por iniciativa del director de juego.
- `## Fracaso y deudas` — no hay fin de partida; ante impago, deuda o cierre de la empresa, se narran las consecuencias reales (incluido pasar `empresa.estado` a `"cerrada"` si corresponde) y la partida continúa.
- `## Al final de cada turno` — ejecutar `python3 simulacion/motor/generar_dashboard.py` y enviar `simulacion/dashboard.html` a Raghib con la herramienta de envío de archivos para que lo vea.
- `## Catálogo de eventos` — ruta a `simulacion/eventos/catalogo.md`.

- [ ] **Step 2: Escribir `COMO_EMPEZAR.md` en la raíz del repositorio, dirigido a Raghib: cómo retomar una partida (basta con hablar con Claude y contar qué decide, no hace falta un comando especial), dónde está el panel visual, y el recordatorio de que las cifras de dinero son aproximadas, no sus datos reales.**

- [ ] **Step 3: Verificar que `CLAUDE.md` tiene las cabeceras requeridas**

Run: `grep -E '^## ' CLAUDE.md`
Expected:
```
## Qué es esto
## Antes de narrar un turno
## Cómo narrar un turno
## Qué cambiar en partida.json y qué no
## Fracaso y deudas
## Al final de cada turno
## Catálogo de eventos
```

- [ ] **Step 4: Commit**

```bash
git add CLAUDE.md COMO_EMPEZAR.md
git commit -m "docs: add game-master instructions and quick-start guide"
```
