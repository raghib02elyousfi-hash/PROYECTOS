# Simulación de empresa — Diseño

## Intención y por qué

Raghib quiere "jugar" a montar una empresa de construcción en España partiendo
de su situación real (trabaja 8h/día como team leader en Nippon Express,
coordina escuelas de atletismo y entrenamientos, está terminando un máster en
Prevención de Riesgos Laborales y ya tiene la carrera de Recursos Humanos y
Relaciones Laborales), sin experiencia previa en construcción. El objetivo no
es ganar una partida, sino practicar en un entorno lo más realista posible
(legal, económico, fiscal, personal) las decisiones que tendría que tomar si
algún día monta esta empresa de verdad, para llegar mejor preparado a esa
decisión. A largo plazo, el plan dentro de la simulación es usar la
constructora como punto de partida para diversificar hacia otros sectores,
como un pequeño grupo empresarial.

## Objetivos

- Que las lecciones aprendidas jugando se puedan trasladar a una decisión
  real de montar una empresa en España.
- Partir de una situación de arranque fiel a la suya: su trabajo actual, su
  horario, sus compromisos (atletismo, máster), su falta de experiencia en
  construcción, con cifras de dinero aproximadas (no las reales) pero
  realistas para ese perfil.
- Reflejar fricción real: papeleo, plazos, impuestos, contratos, clientes que
  no pagan, imprevistos, cansancio y tiempo limitado por el trabajo y el
  máster — no solo números de una hoja de cálculo.
- Incorporar patrones y casos reales del sector de la construcción en España
  (tipos de problemas y decisiones que de verdad le pasan a empresas
  pequeñas) en lugar de eventos aleatorios genéricos.
- Que la partida se pueda "ver" como algo real (panel de estado, calendario,
  cuenta de la empresa, feed de eventos de la semana) y no solo como texto de
  chat.
- Que la partida persista entre sesiones: se pueda retomar días después
  exactamente donde se dejó.
- Diseñarlo de forma que, más adelante, se pueda extender a otros sectores
  sin rehacer el sistema desde cero (aunque la V1 no construye ese segundo
  sector todavía).

## No-objetivos (fuera de esta primera versión)

- No se construye en la V1 la mecánica de un segundo sector/negocio; solo se
  deja la puerta abierta en cómo se diseña el estado.
- No es una app autónoma sin mí: en esta versión, el motor de decisiones y la
  narrativa los lleva Claude en conversación; el panel visual es un reflejo
  de ese estado, no un juego independiente con su propia IA de eventos.
- No usa datos personales/financieros reales de Raghib tal cual (ver
  restricciones).
- No pretende dar asesoría legal, fiscal o laboral profesional real —es una
  simulación con fines de aprendizaje, no un sustituto de un gestor, abogado
  o asesor fiscal real.

## Anti-objetivos (que harían esto un fracaso aunque "funcione")

- Que se convierta en un juego de gestión genérico (tipo tycoon) desconectado
  de su situación real y de cómo funciona de verdad una constructora pequeña
  en España.
- Que sea tan farragoso o lento de jugar que deje de usarse (exceso de
  micro-gestión sin aprendizaje real detrás).
- Que dé una sensación de certeza legal/fiscal que no es real (debe sentirse
  realista pero quedar claro que es una simulación con fines formativos).
- Que pierda la coherencia de los números (dinero, tiempo) por llevar el
  estado solo "de memoria" en la conversación en vez de en archivos.

## Restricciones

- País: España. Las normas legales, fiscales y laborales que aparezcan se
  modelan sobre el marco español (autónomos, sociedades, IAE, Seguridad
  Social, tipos de contrato, licencias de obra, etc.), con el nivel de
  detalle que permita tomar decisiones con criterio, sin pretender ser un
  manual legal exhaustivo.
- Privacidad: se usan cifras de dinero **aproximadas**, no los datos reales
  de Raghib, porque van a quedar guardadas como archivos de texto en este
  repositorio (que es un repositorio git y puede acabar compartido o
  respaldado en otros sitios).
- El estado de la partida vive en archivos del proyecto (no solo en la
  conversación), para que se pueda continuar entre sesiones distintas sin
  perder nada.

## Enfoques considerados

1. **Campaña en texto puro.** Claude narra cada semana y lleva el estado en
   archivos; todo pasa por chat. Más rápido de construir y muy flexible para
   el realismo narrativo, pero no cumple el "quiero verlo como una realidad":
   no hay nada que mirar aparte del texto.
2. **Videojuego con motor de reglas propio.** Una aplicación jugable sola,
   con tablas de eventos y fórmulas codificadas de antemano (sin depender de
   hablar con Claude en cada turno). Muy "real" visualmente y reutilizable,
   pero para que de verdad cubra "todo lo que puede pasar en la realidad"
   (legal, fiscal, casos reales) habría que codificar un reglamento enorme
   antes de que fuera jugable, con riesgo de acabar siendo genérico.
3. **Híbrido (elegido).** Claude actúa como director de juego turno a turno
   (narra, mete casos reales, plantea decisiones con matices legales y
   económicos), mientras un archivo de estado guarda la verdad numérica
   (dinero, calendario, estadísticas, la empresa cuando exista) y, cada
   turno, se regenera un panel visual (dashboard) a partir de ese estado para
   que se vea como algo real: cuenta bancaria, calendario, estado de la
   empresa, feed de eventos/noticias de la semana, documentos (contratos,
   facturas).

Raghib eligió la opción 3.

## Decisiones de diseño ya tomadas

- **Motor de la partida:** conversacional. Cada sesión de juego es una
  conversación con Claude en la que se resuelve una o más semanas. Claude
  lee el estado actual, narra lo que pasa esa semana (incluyendo eventos
  inspirados en casos reales del sector), plantea las decisiones relevantes,
  y tras la respuesta de Raghib actualiza el archivo de estado.
- **Fuente de verdad:** un archivo de estado en el repositorio (JSON),
  versionado por el propio repositorio git, que guarda como mínimo: fecha
  simulada, dinero disponible y deudas, tiempo/energía disponible por
  semana, situación laboral y personal (trabajo en Nippon Express, máster,
  atletismo), la empresa (cuando exista: forma legal, proyectos, empleados,
  cuentas), reputación/contactos, e historial resumido de eventos relevantes.
- **Panel visual:** un dashboard (HTML) que se regenera a partir del archivo
  de estado al final de cada turno o cuando se pida, mostrando de forma
  visual el dinero, el calendario simulado, el estado de la empresa, y un
  feed con los eventos/decisiones de esa semana. No sustituye a la narración
  en chat; es su reflejo visual.
- **Cadencia del tiempo:** por defecto, cada turno de juego avanza 1 semana
  simulada (ajustable: se puede jugar varios turnos/semanas en una misma
  sesión si no hay nada que decidir, o ir más despacio en semanas con mucho
  en juego). No se ata de forma rígida a "1 día real = 1 semana"; es Claude
  quien, al narrar, decide cuánto avanzar según lo que haya pasado y lo que
  Raghib quiera.
- **Punto de partida (V1), con cifras aproximadas, no reales:**
  - Trabajo actual: team leader en empresa de logística (Nippon Express),
    jornada de 8h, ingreso neto mensual aproximado de referencia (se fijará
    una cifra realista para ese puesto, p. ej. en el entorno de 1.400-1.600€
    netos/mes).
  - Ingresos adicionales aproximados por la coordinación de escuelas de
    atletismo y entrenamientos (cifra menor, variable).
  - Ahorros de partida aproximados (una cifra modesta, coherente con alguien
    que trabaja y estudia a la vez, p. ej. en el entorno de 3.000-6.000€).
  - Gastos mensuales aproximados (alquiler/parte de alquiler, suministros,
    transporte, comida).
  - Compromisos de tiempo: máster en PRL en curso (clases/trabajo del
    máster), entrenamientos y coordinación de atletismo, que limitan las
    horas libres semanales disponibles para dedicar a explorar o montar el
    negocio.
  - Conocimiento de construcción: nulo/bajo al empezar (aunque sí tiene
    formación en PRL y en RRHH/relaciones laborales, que sí son relevantes
    para una constructora: prevención de riesgos y gestión de personal).
  - Estas cifras concretas son una propuesta de partida y se pueden ajustar
    antes de empezar a jugar.
  - Estos compromisos **evolucionan**, pero el cambio lo trae Raghib, no el
    sistema por su cuenta: el máster en PRL tiene una fecha de fin real que
    libera horas cuando el calendario simulado llega a ella, y cosas como un
    ascenso, reducir jornada o dejar el trabajo en Nippon Express ocurren
    cuando él las decide y las cuenta en la conversación (p. ej. "esta
    semana pido reducir jornada para dedicarle más tiempo a la obra"), no
    porque Claude dispare ese cambio de forma autónoma sin que él lo haya
    planteado. Claude sí puede narrar hechos del día a día del trabajo
    (una evaluación, una sobrecarga puntual) como contexto, pero la decisión
    de que algo cambie de verdad es suya. El archivo de estado debe modelar
    estos compromisos como algo que cambia con el tiempo y con esas
    decisiones, no como una constante fija ni como algo que el motor altera
    por sorpresa.

## Alcance de la V1

La primera versión jugable cubre, en este orden:

1. **Configuración del estado inicial**: crear el archivo de estado con la
   situación de partida descrita arriba (trabajo, dinero, tiempo, formación,
   cero empresa todavía).
2. **Fase previa a la empresa**: explorar el sector de la construcción desde
   la situación actual — investigar el mercado, decidir forma legal
   (autónomo vs. sociedad), buscar financiación inicial, los primeros
   pasos para conseguir un primer cliente o proyecto — todo compatible con
   seguir trabajando 8h/día y el máster.
3. **El bucle de turno semanal**: narración de la semana con eventos
   (incluidos casos realistas del sector), decisiones a tomar, actualización
   del archivo de estado (dinero, tiempo, energía, empresa) y regeneración
   del panel visual.
4. **Operación básica de la constructora** una vez constituida: presupuestar
   y aceptar obras, contratar, gestionar un proyecto en curso, facturar,
   costes, obligaciones fiscales/laborales básicas, imprevistos típicos
   (retrasos, sobrecostes, impagos, inspecciones).

La expansión a otros sectores queda fuera de la V1: el sistema se diseña
para que sea extensible a ello, pero no se construyen las mecánicas de un
segundo sector todavía.

## Decisiones adicionales (mis llamadas, corregibles)

- **Dónde se juega y cómo se ve el panel.** La partida se juega en
  conversación dentro de este mismo proyecto (Claude Code sobre este repo).
  El archivo de estado es un JSON del repositorio. El panel visual es un
  fichero HTML que se regenera a partir del estado al final de cada turno, y
  te lo envío para que lo veas directamente en la aplicación (sin publicarlo
  fuera, por privacidad, aunque las cifras sean aproximadas). No hace falta
  un comando especial: avanzar de turno es simplemente seguir la
  conversación ("siguiente semana", contar qué decides, etc.).
- **Qué pasa si la empresa fracasa o hay deudas impagables.** No hay "fin de
  partida": se narran las consecuencias reales (impago, posible cierre de la
  empresa, volver a ser autónomo o asalariado, procedimientos como un
  concurso de acreedores si aplica) y la simulación sigue, igual que seguiría
  tu vida real. Esto es coherente con el objetivo de evitar la sensación de
  "tycoon" y con querer ver "todo lo que puede pasar en la realidad",
  incluyendo fracasar y recomponerse.
- **Horizonte de la partida.** No hay límite de tiempo ni condición de
  victoria. Hay una progresión implícita en tres fases (arrancar el negocio
  → consolidarlo → explorar diversificación), pero sin un final forzado; se
  juega mientras aporte valor.
- **Consistencia de los eventos imprevistos.** Se deja al criterio narrativo
  de Claude en cada turno (coherente con el enfoque híbrido elegido), sin un
  sistema de semillas o probabilidades guardadas en el estado. Si con el
  tiempo la dificultad se sintiera arbitraria, se puede añadir más adelante.

## Lo que queda a criterio de quien lo construya

- El formato exacto del archivo de estado (nombres de campos, estructura
  JSON concreta) y el diseño exacto del dashboard HTML, siempre que cumplan
  lo descrito arriba.
- El catálogo inicial de eventos/casos reales de construcción en España que
  se usarán como inspiración para la narración (puede crecer con el tiempo).
- Los valores numéricos exactos de partida (salario, ahorros, gastos) dentro
  de los rangos aproximados indicados, sujetos a ajuste con Raghib antes de
  empezar la primera partida.
- Detalles de presentación del dashboard (colores, disposición) siguiendo
  las guías de diseño de artifacts del proyecto.
