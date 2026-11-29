# Estado de la partida (`partida.json`)

`partida.json` es la fuente de verdad de los números de la simulación. El generador del panel (`simulacion/motor/generar_dashboard.py`) lo lee, y el director de juego lo actualiza al final de cada turno. Las cifras de dinero son aproximadas y no corresponden a datos reales.

## Campos de nivel superior

| Campo | Tipo | Significado |
|---|---|---|
| `calendario` | objeto | Dónde está la partida en el tiempo. |
| `calendario.fecha_simulada` | string `YYYY-MM-DD` | Fecha actual dentro de la simulación. |
| `calendario.semana_numero` | entero | Número de semana de la partida, desde 1. |
| `economia` | objeto | Situación económica del jugador. |
| `economia.dinero_disponible` | entero (puede ser negativo) | Ahorros disponibles en euros. Un valor negativo indica que no se puede cubrir un gasto o impago; se muestra con su signo. |
| `economia.objetivo_colchon_autonomo` | objeto (opcional) | Regla propia del jugador, no del sistema: `minimo`/`maximo` en euros y una `nota`. Al llegar `dinero_disponible` a ese rango, el jugador puede decidir darse de alta como autónomo y dejar su empleo — pero solo si lo decide explícitamente en ese momento, igual que cualquier otro cambio de `tiempo.trabajo`. El panel no lee este campo. |
| `economia.deudas` | entero | Deudas pendientes en euros. |
| `economia.ingresos_mensuales` | lista de `{fuente, importe}` | Ingresos recurrentes al mes: `fuente` (texto) e `importe` (euros). |
| `economia.gastos_mensuales` | entero | Gastos fijos mensuales en euros. |
| `economia.iva_pendiente_hacienda` | entero (opcional) | IVA cobrado en facturas emitidas que todavía no se ha liquidado con Hacienda. No es dinero del jugador aunque esté dentro de `dinero_disponible`: se resta de ahí cuando llegue la declaración trimestral correspondiente (modelo 303). Solo aparece una vez que la empresa factura con IVA. El panel no lee este campo. |
| `economia.pago_unico_paro_pendiente` | objeto (opcional) | Un pago único de paro capitalizado al que el jugador tiene derecho real, pero todavía no cobrado: `importe`, `meses_derecho` y una `condicion` en texto que dice exactamente qué tiene que pasar para que se cobre. Solo se suma a `dinero_disponible` (y se borra este campo) cuando esa condición se cumple de verdad en la narración, nunca antes. El panel no lee este campo. |
| `tiempo` | objeto | Cómo se reparten las horas semanales. |
| `tiempo.horas_libres_semana` | entero | Horas disponibles por semana tras trabajo, máster y atletismo. |
| `tiempo.trabajo` | objeto | Empleo actual: `empresa`, `puesto`, `horas_semana`, `estado` (`"activo"` u otro valor acordado). Solo cambia si Raghib lo decide y lo narra. Campos opcionales una vez que decide dejarlo con preaviso: `aviso_dado` (booleano), `fecha_fin_prevista` (`YYYY-MM-DD`, la fecha en la que de verdad deja de trabajar ahí — hasta llegar a esa fecha, `estado` sigue en `"activo"` y el sueldo sigue entrando), `plan_tras_dejarlo` (texto, cómo repartirá el tiempo libre que gane). Al llegar `calendario.fecha_simulada` a `fecha_fin_prevista`, el director de juego aplica el cambio como ejecución de una decisión que Raghib ya tomó (no es una decisión nueva): `estado` pasa a algo como `"finalizado"`, el sueldo de ese trabajo sale de `economia.ingresos_mensuales`, y `tiempo.horas_libres_semana` sube para reflejar las horas recuperadas. |
| `tiempo.master` | objeto | Máster en curso: `nombre`, `fecha_fin` (`YYYY-MM-DD`, fija), `horas_semana`. Cuando `calendario.fecha_simulada` alcanza `fecha_fin`, el máster termina solo y libera sus horas. |
| `tiempo.atletismo` | objeto | Compromiso de atletismo: `rol` (texto), `horas_semana`. Solo cambia si Raghib lo decide y lo narra. |
| `personal` | objeto | Estado personal del jugador. |
| `personal.energia` | entero 0–100 | Nivel de energía. |
| `personal.estres` | entero 0–100 | Nivel de estrés. |
| `personal.reputacion_construccion` | entero | Reputación en el sector de la construcción. Empieza en 0. |
| `personal.contactos` | lista | Contactos conseguidos en la partida (vacía al inicio). |
| `personal.formacion` | lista de texto | Formación previa y en curso. |
| `personal.conocimiento_construccion` | texto | Nivel de conocimiento del sector (`"nulo"` al inicio). |
| `empresa` | objeto o `null` | La empresa del jugador. `null` mientras no exista ninguna. Ver la forma futura más abajo. |
| `historial_eventos` | lista | Registro cronológico de eventos narrados. Vacía al inicio. El panel muestra solo las últimas entradas. |

Cada entrada de `historial_eventos` tiene siempre esta forma exacta: `{"semana": <entero>, "resumen": "<texto>"}`. El generador lee `evento.get('semana')` y `evento.get('resumen')`; una entrada con otra forma (por ejemplo `{"fecha": ..., "descripcion": ...}`) no falla, pero se muestra en el panel como "Semana None: None".

Todas las claves de nivel superior son obligatorias: `calendario`, `economia`, `tiempo`, `personal`, `empresa`, `historial_eventos`. Si falta alguna, el generador del panel falla indicando su nombre.

## Forma futura de `empresa`

No se crea en la V1 (`empresa` vale `null` en el estado inicial). El generador debe soportar esta forma cuando exista:

```json
{
  "estado": "activa",
  "forma_legal": "autónomo",
  "proyectos": [],
  "empleados": [],
  "cuentas": { "caja": 0, "deudas": 0 }
}
```

- `estado`: `"activa"` o `"cerrada"`. Una empresa `"cerrada"` tras un fracaso no es `null`: significa que hubo una empresa y que cerró. El panel debe reflejarlo así.
- `forma_legal`: texto, por ejemplo `"autónomo"` o `"sociedad limitada"`.
- `fecha_alta` (opcional): string `YYYY-MM-DD`, fecha en la que se dio de alta. Informativo; el panel no lo lee.
- `proyectos`: lista de obras o encargos, cada uno con la forma libre que convenga en el momento (por ejemplo `{cliente, estado, mes}`); no hay un esquema fijo porque el panel no los lee todavía, solo el director de juego los usa para narrar.
- `empleados`: lista de personal contratado.
- `cuentas`: `caja` (dinero de la empresa) y `deudas` (deuda de la empresa), en euros. Un autónomo en España no separa legalmente su dinero personal del de su actividad: `economia.dinero_disponible`/`economia.deudas` es el único lugar donde vive la posición de caja real de Raghib en conjunto. `empresa.cuentas` lleva la contabilidad propia de la empresa para efectos narrativos, no un segundo bote de dinero real.
