# Sesión 6 — Requisitos del MVP

- Proyecto: UPBus — Buses UPB en tiempo real (UPB Santa Cruz)
- Integrantes: Hugo Zuñiga (Product Owner), Andrés Laura Vargas (Scrum Master) y Sebastian Cruz
- Docente: Ing. Alejandro Rodríguez (Certificación I) · Aprobado por Hugo Zuñiga, como Product Owner, el 26/11/2026, con la revisión de Andrés Laura Vargas (T01)
- Fecha: 13/11/2026 · Sprint 1 · Issue: [#1](https://github.com/hugozuniga770/UPBus/issues/1) · Milestone: Sprint 1
- Actualizado: 14/12/2026 · RF-16: se paga durante el viaje o al final, con el viaje Terminado, y el chofer marca el efectivo también a quien subió sin usar la app, por su código exacto (C-47). El 11/12/2026: RF-15: la recarga de un administrador la revisa otro administrador, y nadie se ajusta sus propios créditos; en el servicio real toda recarga se paga en la pasarela de pagos (C-46). El 10/12/2026: RF-05 y RF-23: el recorrido grabado se ajusta a las calles (C-44); RF-21: un recorrido cambiado en la app no lo reemplaza el de las calles al desplegar (C-45). El 09/12/2026: RF-01: si el padrón trae el correo de ejemplo `<código>@upb.example`, la persona se registra con su correo de la UPB (C-43). El 26/11/2026: revisión de T01 (Andrés): RF-01 aclarado y distancia de llegada calibrable en RF-11 (C-33, C-34); entrevista ENT-07 a la encargada del servicio, por escrito (C-35); P-01, P-19 y P-26 respondidas y P-34 nueva. El 25/11/2026: revisión del Product Owner (PO25): el estudiante paga y el chofer revisa los comprobantes, abordaje automático, el administrador da y quita créditos, todo cambio de ruta con aprobación y los viajes simulados no enseñan horas (C-28 a C-32); P-07, P-13, P-22 y P-25 respondidas y P-33 nueva. Antes, ese día: las horas se miden desde la salida programada (C-23), primer viaje grabado (REG-01, Ruta Sur) y P-32. El 18/11/2026: modo registro de paradas y horas, BUS-RF-23 (C-18); padrón con la lista de la clase fuera del repositorio (C-20); criterios nuevos en RF-01, RF-02 y RF-04 (C-21); preguntas P-28 a P-31. Antes, ese mismo día: entrevista ENT-03 a Don Iván (C-16, C-17) y P-25 a P-27. El 16/11/2026: ENT-01 y ENT-02 (C-08 a C-11) y P-19 a P-24
- Historias y criterios: [Sesión 7](sesion-07-modelos.md) · Plan: [Sesiones 8–9](sesion-08-09-plan.md) · Entrevistas: [entrevistas.md](entrevistas.md) · Cambios: [cambios.md](cambios.md) · Siglas: [glosario.md](glosario.md)

## 0. Cómo leer este documento

Cada requisito tiene un ID con el prefijo `BUS` (por ejemplo, `BUS-RF-09`). Dentro del documento se abrevia como RF-09.

| Marca | Significa |
|---|---|
| **[ACUERDO]** | Lo aprobó el Product Owner, o sale de la guía oficial de buses de la UPB. |
| **[PROPUESTA]** | Lo propuso el equipo y el Product Owner todavía no lo aprobó. |
| **[PROVISIONAL]** | Valor que rige mientras no se responda una pregunta abierta (P-xx, sección 6). |
| **[SIMULADO]** | En el MVP funciona con datos simulados. Se indica qué se simula y cómo sería en el servicio real. |

**Datos de los ejemplos.** Todos los criterios usan los mismos datos:

- **Ruta:** Ruta Norte, ingreso de las 06:40 desde La Fontana Family Club. Paradas de ejemplo: La Fontana (inicio, GUIA), Sevilla, Petrol y Campos (ENT-01) y Campus UPB (fin). El orden y las coordenadas de las tres intermedias son **[PROVISIONAL]** (P-18). Llegada límite a la U: 07:40 (ENT-03).
- **Tarifa:** 5 Bs por viaje (GUIA). 1 crédito = 1 Bs.
- **Personas** (códigos y correos de ejemplo **[PROVISIONAL]**, P-01):

| Código | Persona | Correo | En el padrón | Rol en UPBus |
|---|---|---|---|---|
| 70001 | Hugo Zuñiga | hugo.zuniga@upb.example | Activo | Administrador y estudiante |
| 70002 | Sebastian Cruz | sebastian.cruz@upb.example | Activo | Administrador y estudiante |
| 70003 | Andrés Laura Vargas | andres.laura@upb.example | Activo | Administrador y estudiante |
| 70004 | Ismael | ismael@upb.example | Activo | Estudiante |
| 70005 | Lucía Peña (ficticia) | lucia.pena@upb.example | Inactiva | — (para probar rechazos) |
| — | Marco (chofer, ficticio) | marco.chofer@upbus.example | No está en el padrón | Chofer, cuenta creada por el administrador |

- **Padrón de ejemplo y padrón de la clase:** estas cinco personas están en `padron/padron.json`, que sí se sube al repositorio y usan los tests. La lista real de la clase (28 personas, con sus códigos) va en `padron/padron.local.json`, que **no** se sube porque el repositorio es público **[ACUERDO, PO18]** (C-20, P-01).
- **Hora:** todas las fechas y horas son de America/La_Paz. Cada criterio fija su «hora actual».

## 1. Fuentes

| ID | Fuente | Qué aporta |
|---|---|---|
| GUIA | Guía oficial «Buses I-26» de la UPB (PDF) | Rutas, puntos de partida, horarios, costo de 5 Bs, mínimo de 15 estudiantes, sin tiempo de espera, sin desvíos, funcionamiento por WhatsApp |
| PERFIL | Perfil de proyecto presentado el 07/11/2026 | Problema, árbol de problemas, objetivo general, objetivos específicos y las 12 historias iniciales |
| PO13 | Decisiones del Product Owner (Hugo Zuñiga), 13/11/2026 | Tecnología, roles, registro e inicio de sesión, paradas, horas aproximadas, créditos, permisos del chofer y lo que se simula |
| DOC | Indicaciones del docente comunicadas por Hugo, **fecha no registrada** | (1) Créditos en la app en lugar de pagar por QR. (2) Sin espera de 5 minutos: el bus pasa a una hora aproximada y quien no está se queda. |
| ENT | Entrevistas del 16/11/2026: ENT-01 (chofer de la Ruta Norte) y ENT-02 (estudiante de la Ruta Norte, anónima), del 18/11/2026: ENT-03 (Don Iván, coordinador del servicio), y del 26/11/2026: ENT-07 (encargada del servicio en la UPB, anónima, por escrito). Detalle en [entrevistas.md](entrevistas.md) | Paradas reales de la Ruta Norte, cómo se paga hoy, el dispositivo del chofer, que la ubicación se corta, cuánto espera el bus y cómo administra la UPB el servicio |
| PO18 | Decisiones del Product Owner (Hugo Zuñiga), 18/11/2026 | Modo registro para grabar las paradas y sus horas en un viaje real, en lugar de capturas de Maps; padrón con la lista de la clase y correos de ejemplo; roles para la implementación |
| REG-01 | Viaje grabado con el modo registro: Ruta Sur, ingreso de las 06:40, 25/11/2026 ([viajes-grabados.md](viajes-grabados.md)) | Paradas, horas y personas que subieron en cada parada |
| PO25 | Decisiones del Product Owner (Hugo Zuñiga), 25/11/2026, al revisar las historias (T02) | Pago iniciado por el estudiante y revisado por el chofer con los comprobantes; abordaje automático; el administrador da y quita créditos; todo cambio de ruta con aprobación; los viajes simulados no enseñan horas; transferencias y retiros de estudiantes fuera del MVP |

## 2. Alcance del MVP

**Incluye:** registro con el padrón, inicio y cierre de sesión, gestión de usuarios, rutas con paradas y horarios, viajes con el bus en vivo, «Voy a subir», ubicación del estudiante, paradas propuestas, horas aproximadas por parada, modo registro de paradas y horas, aviso de bus cerca, registro de quién subió, créditos (recarga, pago, comprobante, devolución y retiro), chat directo, chat de ruta, modificación de rutas y aviso de mínimo de estudiantes.

**Actores:** estudiante, chofer y administrador. Un administrador también puede usar las funciones de estudiante, porque también lo es **[ACUERDO, PO13]**. En el MVP los administradores son los integrantes del equipo; en el servicio real lo sería Recursos Humanos, el área de la UPB que hoy administra el servicio (ENT-07).

### Qué puede hacer cada rol

| Función | Estudiante | Chofer | Administrador |
|---|---|---|---|
| Ver rutas, paradas, horarios y el bus en vivo | Sí | Sí | Sí |
| «Voy a subir», compartir ubicación, «He subido» | Sí | No | Sí (como estudiante) |
| Proponer una parada | Sí | Sí | Sí |
| Grabar paradas y horas con el modo registro (RF-23) | No | Sí; sus paradas nuevas quedan propuestas | Sí; sus paradas nuevas quedan aprobadas |
| Ver sus viajes asignados, iniciarlos y terminarlos | No | Sí, solo los suyos | No |
| Ver estudiantes confirmados y su ubicación | No | Solo durante su viaje | Sí |
| Marcar «subió» o «no se presentó» | No | Solo en su viaje | No |
| Recargar créditos y pagar el viaje | Sí | No | Sí (como estudiante) |
| Ver y revisar los comprobantes de un viaje | Los suyos | Solo los de su viaje; busca por código, nombre o ID y marca quién pagó en efectivo | Todos |
| Retirar saldo | No | Sí, el suyo | No |
| Chat directo y chat de la ruta | Sí | Solo de su viaje y su ruta | Sí |
| Modificar una ruta | No | Propone cambios a su ruta; todos quedan pendientes (RF-21) | Sí |
| Crear y eliminar choferes y personas | No | No | Sí |
| Aprobar recargas (simulado) y cambios de ruta | No | No | Sí |
| Dar y quitar créditos a una cuenta, con un motivo (RF-15) | No | No | Sí |

El chofer **no** puede ver otros viajes, ver datos de estudiantes fuera de su viaje ni gestionar usuarios **[ACUERDO, PO13]**.

### Lo que se simula en el MVP (declarado)

| Qué | Cómo funciona en el MVP | Cómo sería en el servicio real |
|---|---|---|
| Ubicación del bus | Un simulador recorre la ruta y envía posiciones como si fuera el dispositivo del chofer | La pantalla del bus, que tiene Wi-Fi, Chrome y GPS (ENT-01), o el celular del chofer con cargador; en los dos casos, con la página siempre abierta |
| Ubicación del estudiante | Posiciones simuladas (por ahora, las de Ismael) | El GPS del celular del estudiante |
| Recarga de créditos | El estudiante pide la recarga y un administrador la aprueba | Una pasarela de pagos cobra a una cuenta de la empresa de transporte, no de la UPB, que prefiere no manejar pagos (ENT-07); cuando aprueba el pago, se cargan los créditos |
| Retiro del chofer | Se registra el retiro y el saldo baja | Transferencia a la cuenta del chofer, coordinada con Recursos Humanos (ENT-07) |
| Padrón de la UPB | Un archivo JSON de solo lectura. En el repositorio va el de ejemplo (`padron/padron.json`); en las computadoras del equipo, la lista de la clase (`padron/padron.local.json`, C-20) | La base de datos oficial de la universidad: código y nombre de cada estudiante, que se piden a Sistemas por la jefatura de carrera (ENT-07) |

**Lo que no se simula:** las paradas y sus horas de paso. Se graban con el GPS real del celular en el modo registro (RF-23), durante viajes reales **[ACUERDO, PO18]**.

### Limitaciones del MVP (declaradas)

- La app es web. El GPS real del chofer exige la página abierta y la pantalla encendida; no se hace una app nativa **[ACUERDO, PO13]**. Según ENT-01, el bus tiene una pantalla con Wi-Fi, Chrome y GPS en la que el chofer podría dejar la página abierta (P-20).
- El bus no espera: no existe un tiempo de espera configurable **[ACUERDO, DOC]** (P-19).
- Los avisos se muestran dentro de la app abierta; no se envían por WhatsApp, correo ni SMS **[PROPUESTA]**.
- El chat es solo de texto **[PROVISIONAL]** (P-10).
- El navegador solo entrega el GPS a una página segura (HTTPS) o abierta en la misma computadora. Mientras no haya hosting (P-16), el modo registro se abre en el celular con un túnel HTTPS gratuito. Si la página no abre en el viaje, el plan B son capturas de Maps con la hora de cada parada (P-29).
- Para adoptar la app de verdad, la UPB pide una demostración de que funciona por completo y que su información sea de uso exclusivo de la universidad, sin acceso de personas externas (ENT-07). El MVP es un proyecto de la materia: una prueba piloto con la UPB queda para después de la demo.

**Fuera del MVP:** aplicación móvil nativa, pasarela de pagos real, transferencias de créditos entre estudiantes y retiro de créditos de los estudiantes (C-31), facturación e impuestos (P-08), faltas de comportamiento del reglamento y conexión con el sistema real de la UPB.

## 3. Requisitos funcionales

### BUS-RF-01 — Registro con el padrón

- Origen: PERFIL; PO13 («tal como el de Raúl»). Prioridad: alta.
- Estado: **[ACUERDO]** (PO13). El padrón es **[SIMULADO]**. Recorrido aclarado en la revisión de T01 **[ACUERDO]** (C-33).
- Entrevistas: ENT-07: la UPB podría dar un padrón real con el código y el nombre de cada estudiante, pidiéndolo a Sistemas por la jefatura de carrera. El código es una secuencia de números única y el correo institucional es `@upb.edu` (P-01).
- Requisito: quien no tiene sesión llega a la pantalla de inicio de sesión, que lleva a «Crea tu cuenta» **[ACUERDO]** (C-33). Para crearla, la persona escribe su código **y** su correo. El sistema los busca en el padrón y, si cumplen todo, la persona elige su contraseña, la escribe dos veces, se crea su cuenta y queda con la sesión abierta. Desde entonces entra con su cuenta, que se valida con la BD y no con el padrón (RF-02). El registro se rechaza, en este orden, si:
  1. el código no existe en el padrón («código no encontrado en el padrón»);
  2. el correo no es el de ese código («el correo no corresponde a ese código»). Si el padrón trae el correo de ejemplo `<código>@upb.example` (la lista de la clase no tenía un correo de la UPB), se acepta cualquier correo `@upb.edu` o `@upb.edu.bo` y la cuenta queda con ese correo, siempre que ninguna otra cuenta lo use («ya existe una cuenta con ese correo») **[ACUERDO]** (C-43);
  3. la persona está inactiva («persona no activa en el padrón»);
  4. la persona ya tiene cuenta («ya tienes una cuenta»);
  5. la contraseña y su confirmación no coinciden («las contraseñas no coinciden»). Se comprueba antes que las reglas de contraseña de Django.

  El padrón es de solo lectura: el sistema nunca lo modifica y no guarda contraseñas en él **[PROVISIONAL]** (P-04).

  La cuenta toma el rol que indica el padrón: estudiante o administrador. Los integrantes del equipo son administradores y, como también son estudiantes, pueden usar las funciones de estudiante **[ACUERDO, PO13]**.
- Criterio de aceptación:
  - Aceptación: Ismael (70004, ismael@upb.example), sin cuenta, se registra con una contraseña válida. Se crea su cuenta con rol estudiante y el padrón no cambia.
  - Aceptación: Hugo (70001, administrador en el padrón) se registra. Su cuenta queda con rol administrador y puede usar también las funciones de estudiante.
  - Rechazo: Lucía (70005, inactiva) intenta registrarse. Se rechaza por «persona no activa en el padrón» y no se crea ninguna cuenta.
  - Rechazo: Ismael escribe dos contraseñas distintas. Se rechaza por «las contraseñas no coinciden» y no se crea ninguna cuenta.

### BUS-RF-02 — Inicio y cierre de sesión con código o correo

- Origen: PO13. Prioridad: alta.
- Estado: **[ACUERDO]** (PO13).
- Requisito: el usuario entra con su código **o** su correo, cualquiera de los dos, y su contraseña. Se comparan con su cuenta en la BD, sin consultar el padrón. Si algo falla, el mensaje es siempre «Código, correo o contraseña incorrectos», sin decir cuál. Al cerrar sesión, las operaciones vuelven a pedir inicio de sesión.
- Criterio de aceptación:
  - Situación inicial: Ismael tiene cuenta.
  - Aceptación: entra con su código 70004 y su contraseña; también entra con su correo y la misma contraseña.
  - Rechazo: con una contraseña incorrecta recibe «Código, correo o contraseña incorrectos», el mismo mensaje que con un código inexistente.
  - Límite: Ismael cierra sesión y vuelve a pedir la lista de rutas. Se rechaza por «debes iniciar sesión».

### BUS-RF-03 — Roles y permisos

- Origen: PERFIL; PO13. Prioridad: alta.
- Estado: **[ACUERDO]** (PO13).
- Requisito: cada cuenta tiene un rol: estudiante, chofer o administrador. Cada operación comprueba el rol en el servidor según la tabla de la sección 2; que un botón no aparezca no protege nada. Un administrador puede usar también las funciones de estudiante.
- Criterio de aceptación:
  - Aceptación: Hugo (administrador) marca «Voy a subir» en un viaje, igual que un estudiante.
  - Rechazo: Ismael (estudiante) intenta crear una cuenta de chofer. Se rechaza por «solo el administrador puede hacer esto» y no se crea nada.
  - Rechazo: Marco (chofer) pide los estudiantes de un viaje que no es suyo. Se rechaza por «este viaje no es tuyo».

### BUS-RF-04 — Gestión de usuarios

- Origen: PO13. Prioridad: alta.
- Estado: **[ACUERDO]** (PO13). La relación con el padrón es **[PROVISIONAL]** (P-04).
- Requisito: el administrador crea y elimina cuentas de chofer y de personas (estudiantes nuevos). Las cuentas de chofer no salen del padrón: las crea el administrador.
- Eliminar una cuenta la **desactiva**: la persona ya no puede entrar, pero se conservan sus viajes y comprobantes **[PROVISIONAL]** (P-23). Un administrador no puede eliminar su propia cuenta («no puedes eliminar tu propia cuenta»).
- Criterio de aceptación:
  - Aceptación: Hugo crea la cuenta de chofer de Marco; Marco puede iniciar sesión y ve solo las funciones de chofer.
  - Rechazo: Hugo intenta crear una cuenta con un correo que ya existe. Se rechaza por «ya existe una cuenta con ese correo».
  - Aceptación: Hugo elimina la cuenta de Marco. La cuenta queda desactivada, no borrada, y Marco ya no puede entrar: recibe «Código, correo o contraseña incorrectos».

### BUS-RF-05 — Rutas, paradas y horarios

- Origen: GUIA; PERFIL. Prioridad: alta.
- Estado: **[ACUERDO]** rutas, puntos de partida y horarios (GUIA). Las paradas, su orden, el recorrido y las horas se graban con el modo registro (RF-23) **[ACUERDO, PO18]**; mientras una ruta no se grabe, se muestra sin paradas. El recorrido grabado se ajusta a las calles con OSRM (`ajustar_recorrido`) y, si ese archivo está en el repositorio, el mapa y el simulador usan ese: el bus sigue la ruta también donde el GPS no tomó puntos (C-44).
- Requisito: cualquier usuario ve cada ruta en un mapa, con su recorrido, sus paradas en orden, sus horarios de ingreso y salida y la hora aproximada de paso por cada parada (RF-11). Todos ven las paradas aprobadas; el chofer y el administrador ven también las propuestas. Consultar no modifica nada.
- Criterio de aceptación:
  - Aceptación: Ismael abre la Ruta Norte y ve el recorrido, las paradas La Fontana, Sevilla, Petrol, Campos y Campus UPB, y los horarios de ingreso 06:40, 11:00, 13:00 y 15:30. Nada cambia en la BD.

### BUS-RF-06 — Viaje: iniciar y terminar

- Origen: PERFIL; PO13. Prioridad: alta.
- Estado: **[ACUERDO]** (PO13).
- Requisito: un **viaje** es una salida concreta: ruta, horario, fecha y chofer. Sus estados son Programado → En curso → Terminado, o Cancelado. Solo el chofer asignado lo inicia y lo termina. Un chofer tiene un solo viaje en curso a la vez.
- Criterio de aceptación:
  - Situación inicial: Marco tiene asignado el viaje Ruta Norte 06:40 del lunes 16/11. Son las 06:38.
  - Aceptación: Marco inicia el viaje; pasa a En curso y queda la hora de inicio.
  - Rechazo: Marco intenta iniciar otro viaje sin terminar el primero. Se rechaza por «ya tienes un viaje en curso».

### BUS-RF-07 — Ubicación del bus en vivo

- Origen: PERFIL; ENT-01 («hay veces se corta en tiempo real, tengo que volver a ponerlo»); ENT-02 (lo que más pediría: «que mejoren la ubicación»). Prioridad: alta, porque es el problema central y las dos entrevistas lo confirman.
- Estado: **[ACUERDO]** (PO13). Fuente de la ubicación **[SIMULADO]**.
- Requisito: mientras el viaje está En curso, la posición del bus se guarda y se envía en tiempo real a quienes miran esa ruta. Si el viaje no está En curso, no se aceptan posiciones. Si deja de llegar la señal, se muestra la última posición con su hora.
- Criterio de aceptación:
  - Aceptación: con el viaje En curso, llega una posición del bus; queda guardada como la última y los estudiantes de la ruta la reciben.
  - Rechazo: llega una posición para un viaje Terminado. Se rechaza por «el viaje no está en curso» y no se guarda.

### BUS-RF-08 — Ubicación del estudiante

- Origen: PO13. Prioridad: alta.
- Estado: **[ACUERDO]** (PO13). Fuente de la ubicación **[SIMULADO]**.
- Entrevistas: ENT-07: «La ubicación de los estudiantes es una información sensible que no es necesaria manejar para la operación del servicio». Por eso compartirla es opcional, solo se guarda la última y se borra al cerrarse el aviso: no se guarda un historial de ubicaciones, como se propuso en la revisión de T01 (C-35).
- Requisito: el estudiante que marcó «Voy a subir» puede compartir su ubicación. La ve solo el chofer de ese viaje (y el administrador). Se deja de compartir en cualquiera de estos casos: queda A bordo (lo marque él, el chofer o la app, RF-14), queda «no se presentó», cancela su aviso o el viaje termina.
- Criterio de aceptación:
  - Aceptación: Ismael comparte su ubicación en el viaje de las 06:40; Marco la ve.
  - Límite: Marco marca «subió» a Ismael; la ubicación de Ismael deja de compartirse en ese momento.

### BUS-RF-09 — «Voy a subir»

- Origen: PERFIL; PO13; DOC. Prioridad: alta.
- Estado: **[ACUERDO]** (PO13, DOC).
- Entrevistas: ENT-02 está de acuerdo con que el bus no espere («porque después no llegamos [a la U]»). ENT-01 cuenta que hoy espera «hasta dos minutos», y como máximo uno más, y ENT-03 dice que «mayormente son 2 minutos» (P-19).
- Requisito: el estudiante marca «Voy a subir» para un viaje concreto y una parada. Al chofer le llega la alerta con su nombre y su parada. Puede cancelarlo mientras el bus no haya pasado su parada. El bus no espera: si el bus pasa la parada y llega a la siguiente sin que el estudiante haya subido ni cancelado, el aviso se cierra solo como «no se presentó» **[PROVISIONAL]** (P-33). Se espera a la parada siguiente para que alcance a marcar «He subido» o la app detecte que subió (C-30). Un estudiante tiene un solo «Voy a subir» por viaje.
- Criterio de aceptación:
  - Aceptación: Ismael marca «Voy a subir» en Sevilla para el viaje de las 06:40. Queda Confirmado y a Marco le llega «Ismael va a subir en Sevilla».
  - Rechazo: Ismael lo marca de nuevo para el mismo viaje. Se rechaza por «ya avisaste que vas a subir en este viaje».
  - Límite: el bus pasa Sevilla y llega a Petrol sin que Ismael suba. El aviso queda como «no se presentó».

### BUS-RF-10 — Paradas propuestas y paradas activas

- Origen: PO13. Prioridad: media.
- Estado: **[ACUERDO]** que estudiantes y choferes proponen paradas y que una parada solo está activa si hay alguien esperando (PO13). Cuándo queda guardada una parada propuesta: **[PROVISIONAL]** (P-05).
- Entrevistas: ENT-02 no propondría paradas, y ENT-01 dice que los estudiantes suben «todos los días [en] los mismos destinos». Por eso es el recorte 2 propuesto en el plan (C-12). ENT-03: las paradas nuevas las decide la UPB, lo que apoya que una parada propuesta solo quede guardada si la aprueba el administrador (P-05).
- Requisito: el estudiante y el chofer pueden proponer una parada sobre el recorrido de la ruta; no pueden modificar el recorrido. En cada viaje, una parada está **activa** solo si al menos un estudiante con «Voy a subir» en ella comparte su ubicación. Si no hay nadie, la parada no se enciende y no genera avisos.
- Criterio de aceptación:
  - Aceptación: Ismael propone la parada «Av. Banzer y 4to anillo» sobre el recorrido de la Ruta Norte. Queda registrada como propuesta.
  - Límite: en el viaje de las 06:40 nadie marcó Sevilla. La parada no está activa y el chofer no recibe avisos de ella.
  - Rechazo: Ismael propone una parada a más de 200 m del recorrido. Se rechaza por «la parada debe estar sobre la ruta» (P-07).

### BUS-RF-11 — Horas aproximadas por parada

- Origen: PO13; DOC. Prioridad: media.
- Estado: **[ACUERDO]** (PO13, DOC). Cantidad de viajes del promedio **[PROVISIONAL]** (P-11). Distancia de llegada calibrable **[ACUERDO]** (C-34).
- Requisito: el bus «llega» a una parada cuando pasa a menos de la **distancia de llegada**: 50 m al empezar. Esa distancia se cambia sin tocar el código, para calibrarla con los viajes de prueba **[ACUERDO]** (C-34); la usan también el modo registro (RF-23) y el simulador. El sistema guarda la hora real de cada paso. La hora aproximada de una parada es la del primer viaje registrado y luego se ajusta con el promedio de los últimos viajes. A cada estudiante se le muestra a qué hora aproximada pasará el bus por su parada.
- Cómo se calcula: cada paso guarda cuántos minutos después de la **salida programada** del horario llegó el bus a la parada, aunque haya salido antes o después (C-23). La hora aproximada es esa salida más el promedio de esos minutos en los últimos 5 pasos (P-11), redondeada hacia abajo para que nadie llegue tarde: si el bus pasó a las 07:00:54, la parada muestra 07:00. Si ese horario todavía no tiene pasos, se usan los de otro horario del mismo sentido; si tampoco hay, la parada se muestra sin hora. Los pasos salen del modo registro (RF-23) y, cuando exista, del viaje en vivo (RF-07). Los viajes del simulador (T23) no cuentan: solo enseñan horas los viajes reales **[ACUERDO, PO25]** (C-28).
- Criterio de aceptación:
  - Aceptación: en el primer viaje, el bus pasa a 30 m de Sevilla a las 06:58. La hora aproximada de esa parada queda en 06:58.
  - Límite: en el segundo viaje pasa a las 07:02. La hora aproximada pasa a ser 07:00.
  - Límite: el bus pasa a 80 m de la parada. No cuenta como llegada.

### BUS-RF-12 — Sugerencia de saltar una parada

- Origen: PO13. Prioridad: baja.
- Estado: **[ACUERDO]** (PO13): la app solo avisa; el chofer decide.
- Requisito: si el bus va atrasado respecto de su hora de llegada a la U y en la siguiente parada no hay nadie confirmado ni a menos de 500 m, la app le sugiere al chofer no detenerse. Nunca decide por él.
- Criterio de aceptación:
  - Aceptación: el bus va 6 minutos atrasado y Sevilla no tiene confirmados. A Marco le aparece «Nadie espera en Sevilla: puedes seguir».
  - Límite: hay un estudiante confirmado a 300 m. No se muestra la sugerencia.

### BUS-RF-13 — Aviso de bus cerca

- Origen: PERFIL; PO13. Prioridad: media.
- Estado: **[ACUERDO]** 500 m (PO13).
- Requisito: el estudiante con «Voy a subir» recibe un aviso cuando el bus está a 500 m o menos de su parada. Se avisa una sola vez por viaje.
- Criterio de aceptación:
  - Aceptación: el bus queda a 480 m de Sevilla; Ismael recibe «Tu bus está cerca».
  - Límite: a 520 m no recibe aviso.

### BUS-RF-14 — Registrar quién subió

- Origen: PO13. Prioridad: alta.
- Estado: **[ACUERDO]** (PO13, PO25). Las distancias del abordaje automático son **[PROVISIONAL]** (P-33).
- Requisito: el abordaje se registra cuando el estudiante toca «He subido», cuando el chofer marca «subió» o, si el estudiante comparte su ubicación, sin que nadie toque nada: cuando el bus ya se alejó más de 100 m de su parada y dos ubicaciones seguidas del estudiante están a menos de 50 m del bus **[ACUERDO, PO25]** (C-30, P-33). Registrar el abordaje no cobra el viaje: lo paga el estudiante (RF-16). Al chofer le aparece el nombre con «ha subido» y si ya pagó.
- Criterio de aceptación:
  - Aceptación: Ismael toca «He subido». Queda como A bordo, sin cobro, y a Marco le aparece «Ismael: ha subido».
  - Aceptación: Ismael comparte su ubicación; el bus sale de Sevilla y la ubicación de Ismael avanza con el bus. Queda A bordo sin que nadie toque nada.
  - Rechazo: Ismael toca «He subido» en un viaje Terminado. Se rechaza por «el viaje ya terminó».

### BUS-RF-15 — Recarga de créditos

- Origen: DOC; PO13. Prioridad: media.
- Estado: **[ACUERDO]** (PO13). La aprobación del pago es **[SIMULADO]**.
- Entrevistas: ENT-07: la UPB contrata el servicio tercerizado y la empresa fija la tarifa; sería preferible mantener el método de pago actual, para que la universidad no maneje pagos adicionales. En el servicio real, los créditos los administraría la empresa, no la UPB (P-26).
- Requisito: el estudiante pide una recarga eligiendo un monto. El monto mínimo es 5 Bs y solo se aceptan múltiplos de 5, sin tope **[PROVISIONAL]** (P-15). La recarga queda Pendiente hasta que se aprueba; al aprobarse, se suman los créditos. En el MVP la aprueba un administrador; en el servicio real la aprobaría la pasarela de pagos. Un administrador no necesita créditos; si alguna vez recarga, su recarga la aprueba o rechaza **otro** administrador, y en el servicio real la pagaría igual en la pasarela **[ACUERDO, PO 11/12]** (C-46). El administrador también puede dar y quitar créditos a cualquier cuenta, con un motivo, y cada ajuste queda como movimiento (a la suya no: sus créditos los ajusta otro administrador, C-46); un ajuste no puede dejar el saldo en negativo **[ACUERDO, PO25]** (C-29): sirve para la demo y para corregir errores, como una recarga de más. En el MVP los estudiantes no se transfieren créditos ni los retiran (C-31).
- Criterio de aceptación:
  - Aceptación: Ismael pide recargar 20 Bs y Hugo la aprueba. El saldo de Ismael sube 20 créditos y queda el movimiento.
  - Rechazo: Ismael pide recargar 12 Bs. Se rechaza por «el monto debe ser múltiplo de 5» y no se registra nada.
  - Límite: pide 5 Bs; se acepta.
  - Aceptación: Hugo le da 50 créditos a Ismael con el motivo «demo» y después le quita 10. El saldo de Ismael queda en 40 y quedan los dos movimientos.

### BUS-RF-16 — Pago del viaje y comprobante

- Origen: GUIA (5 Bs); DOC; PO13. Prioridad: media.
- Estado: **[ACUERDO]** (PO13).
- Entrevistas: hoy el chofer cobra por QR y en efectivo; en la salida le pagan al subir y en el ingreso de la mañana, al final del viaje (ENT-01, P-22). El chofer recibe el dinero y la empresa entrega la factura (ENT-01, P-08). ENT-02 prefiere pagar desde la app.
- Requisito: el pago no es automático **[ACUERDO, PO25]** (C-31). El estudiante paga su viaje con 5 créditos desde la app, mientras el viaje está En curso o al final, con el viaje Terminado **[ACUERDO, Product Owner 10/12]** (C-47), y pasan al saldo del chofer. Un viaje Programado o Cancelado no se cobra. Los viajes terminados en que subió y que todavía no pagó le quedan en «Viajes por pagar», en Créditos. Paga una sola vez por viaje. Cada pago genera un comprobante con ID de pago, código, correo y nombre del estudiante, ruta, viaje, fecha, hora y monto, y el estudiante lo vuelve a ver cuando vuelve a la pantalla. Al final de la ruta, como hoy, el chofer revisa los pagos: tiene la lista de comprobantes de su viaje con el total, busca por código, nombre o ID y ve quién dice «pagado»; a quien pagó en efectivo lo marca «pagó en efectivo» (P-13): de la lista de quienes avisaron «Voy a subir» o, si subió sin usar la app, escribiendo su código exacto, para no mostrarle estudiantes de otros viajes (C-47).
- Criterio de aceptación:
  - Aceptación: Ismael, con 10 créditos, paga el viaje. Queda con 5, el saldo de Marco sube 5 y existe un comprobante con su ID.
  - Límite: Ismael, con 3 créditos, intenta pagar. Se rechaza por «saldo insuficiente: paga en efectivo» y no se cobra nada.
  - Rechazo: se envía dos veces el mismo pago. Se cobra una sola vez.

### BUS-RF-17 — Devolución por viaje cancelado

- Origen: PO13. Prioridad: baja.
- Estado: **[ACUERDO]** (PO13).
- Requisito: si un viaje se cancela después de que un estudiante pagó con créditos, se le devuelven los 5 créditos y se descuentan del saldo del chofer. La devolución queda como un movimiento propio; el pago original no se borra.
- Pendiente: si el chofer ya retiró su saldo, la devolución lo dejaría en negativo (P-24).
- Criterio de aceptación:
  - Aceptación: el viaje se cancela con el pago de Ismael hecho. Ismael recupera 5 créditos y quedan los dos movimientos: el pago y la devolución.

### BUS-RF-18 — Retiro del saldo del chofer

- Origen: DOC; PO13. Prioridad: baja.
- Estado: **[ACUERDO]** el chofer retira solo, sin aprobación (PO13). El retiro es **[SIMULADO]**.
- Entrevistas: ENT-07: el control de los retiros debe coordinarse con Recursos Humanos. En el MVP el retiro es simulado; en el servicio real, Recursos Humanos acordaría cómo se controla.
- Requisito: el chofer retira todo o parte de su saldo. El saldo nunca queda en negativo.
- Criterio de aceptación:
  - Aceptación: Marco, con 40 Bs de saldo, retira 40. Queda en 0 y existe el movimiento de retiro.
  - Rechazo: Marco, con 40 Bs, intenta retirar 50. Se rechaza por «saldo insuficiente» y nada cambia.

### BUS-RF-19 — Chat directo

- Origen: PERFIL; PO13. Prioridad: media.
- Estado: **[ACUERDO]** (PO13). Mensajes rápidos concretos **[PROVISIONAL]** hasta ENT-01.
- Requisito: el estudiante y el chofer de un viaje pueden escribirse. El chofer dispone de respuestas rápidas para no escribir mientras maneja. El chat directo existe solo entre un estudiante con «Voy a subir» y el chofer de ese viaje.
- Criterio de aceptación:
  - Aceptación: Ismael, confirmado en el viaje, le escribe a Marco «Ya estoy en la parada»; Marco lo recibe con el nombre y la hora.
  - Rechazo: Ismael intenta escribirle al chofer de un viaje en el que no está confirmado. Se rechaza por «no estás en este viaje».

### BUS-RF-20 — Chat de la ruta

- Origen: PERFIL; PO13 («reemplazar el grupo de WhatsApp»). Prioridad: media.
- Estado: **[ACUERDO]** (PO13). Quiénes pertenecen **[PROVISIONAL]** (P-09). Solo texto **[PROVISIONAL]** (P-10).
- Requisito: cada ruta tiene un chat con los estudiantes que la eligieron y su chofer. Cada mensaje muestra quién lo envió y la hora.
- Criterio de aceptación:
  - Aceptación: Ismael, que eligió la Ruta Norte, escribe en su chat; lo ven los demás miembros.
  - Rechazo: Ismael intenta escribir en el chat de la Ruta Sur, que no eligió. Se rechaza por «no eres parte de esta ruta».

### BUS-RF-21 — Modificación de una ruta

- Origen: PO13. Prioridad: baja.
- Estado: **[ACUERDO]** quién puede y que la hora de llegada a la U no se toca (PO13). Todo cambio requiere aprobación **[ACUERDO, PO25]** (C-32).
- Entrevistas: ENT-01 cambia de ruta «casi nunca: la misma ruta nomás, siempre», porque en esa zona no hay espacio para maniobrar. Por eso es el recorte 1 propuesto en el plan (C-12). ENT-03: los cambios de ruta los decide la UPB. Se propone que el chofer solo proponga cambios y que todos los apruebe el administrador (C-17, P-25). ENT-07: los choferes deben seguir su ruta, salvo desvíos de emergencia por fuerza mayor. Un desvío así no es un cambio de ruta: no pide aprobación ni se registra (C-35).
- Requisito: los estudiantes no modifican rutas. El chofer propone cambios a las paradas, sus horas y el recorrido de su ruta, y todo cambio queda Pendiente hasta que un administrador lo aprueba o lo rechaza **[ACUERDO, PO25]** (C-32, P-25). Los cambios que hace un administrador se aplican directamente. Nadie más que el administrador puede cambiar la hora de llegada a la U. Un recorrido cambiado así no lo reemplaza el recorrido por las calles del repositorio cuando se despliega la app (C-45).
- Criterio de aceptación:
  - Aceptación: Marco mueve un punto del recorrido 80 m. El cambio queda Pendiente y la ruta sigue igual.
  - Aceptación: Hugo aprueba el cambio pendiente de Marco. El cambio se aplica a la ruta.
  - Rechazo: Marco intenta cambiar la hora de llegada a la U. Se rechaza por «no puedes cambiar la hora de llegada a la U».

### BUS-RF-22 — Aviso de mínimo de estudiantes

- Origen: GUIA (mínimo 15); PO13. Prioridad: baja.
- Estado: **[ACUERDO]** la app solo avisa al administrador (PO13). Anticipación **[PROVISIONAL]** (P-17).
- Entrevistas: según ENT-03, habilitar, no habilitar o cancelar una ruta lo decide la UPB, no los choferes. Confirma que la app solo avisa al administrador. ENT-07: antes del semestre los estudiantes se inscriben a una ruta y, si no llega al mínimo, la ruta no se habilita; una ruta nueva se pide por escrito. El aviso de la app es por viaje y solo informa.
- Requisito: el administrador y el chofer ven cuántos estudiantes confirmaron cada viaje. Si faltando 30 minutos para la salida hay menos de 15 confirmados, el administrador recibe un aviso. La app no cancela ni cierra el viaje: sigue disponible hasta que el administrador lo conversa con DAE y deciden si se mantiene **[ACUERDO, PO25]**. Entre 12 y 15 estudiantes es lo normal; con lluvia o mal clima bajan, porque la gente prefiere taxis.
- Criterio de aceptación:
  - Aceptación: a las 06:10 el viaje de las 06:40 tiene 9 confirmados; Hugo recibe el aviso y el viaje sigue Programado.
  - Límite: con 15 confirmados no hay aviso.

### BUS-RF-23 — Modo registro de paradas y horas

- Origen: PO18 («que mientras se vaya utilizando en el primer viaje haya modo registro solo para la cuenta administrador o chofer, y cuando toque parada, se registre hora y la parada por el GPS»). Prioridad: alta, porque sin paradas no funcionan RF-05, RF-09, RF-11 ni RF-13.
- Estado: **[ACUERDO]** (PO18). Reemplaza el plan de sacar capturas de Maps en cada parada (C-18). Usa el GPS real, no simulado.
- Requisito: un chofer o un administrador inicia un **registro** en un viaje real, eligiendo la ruta y el horario. Mientras el registro está en curso:
  1. La página sigue el GPS del celular, guarda el recorrido (un punto cada 15 segundos o cada 40 m) y mantiene la pantalla encendida.
  2. Al llegar a una parada, la persona toca «Parada» y se guardan la posición, la precisión del GPS y la hora. Los minutos se cuentan desde la salida programada del horario (C-23).
  3. Si no hay señal, las marcas esperan en el celular y se envían cuando vuelve la conexión. Una marca reenviada se guarda una sola vez. La persona puede descargar un respaldo del registro, que el administrador importa después si algo falló.

  Al terminar el registro, cada marca a menos de la distancia de llegada de RF-11 (50 m al empezar, C-34) de una parada que ya existe cuenta como un paso por esa parada; si no hay ninguna, se crea una parada nueva. La parada nueva queda **aprobada** si la grabó un administrador y **propuesta** si la grabó un chofer (P-28). Con los pasos se recalculan las horas aproximadas (RF-11) y el orden de las paradas, que sale de los minutos promedio de los viajes de ingreso. El primer registro con dos o más puntos da el recorrido de la ruta; si su recorrido ajustado a las calles ya está en el repositorio, se usa ese (C-44).

  Se rechaza si:
  1. quien lo usa es un estudiante («solo un chofer o un administrador puede usar el modo registro»);
  2. ya tiene un registro en curso («ya tienes un registro en curso»);
  3. el horario no es de esa ruta («ese horario no es de esta ruta»);
  4. marca una parada a menos de 50 m de otra marca del mismo registro («ya marcaste una parada a menos de 50 m»);
  5. quiere terminar sin haber marcado ninguna parada («no marcaste ninguna parada»).
- Criterio de aceptación:
  - Aceptación: el viernes 20/11, Sebastian (administrador) graba la Ruta Norte de las 06:40 y marca La Fontana a las 06:40, Sevilla a las 06:58 y Campus UPB a las 07:35. Al terminar quedan tres paradas aprobadas, en ese orden, y la hora aproximada de Sevilla es 06:58.
  - Límite: el lunes 23/11 graba de nuevo: el bus sale a las 06:41 y marca a 30 m de Sevilla a las 07:02, 22 minutos después de la salida programada de las 06:40. No se crea otra parada y la hora aproximada de Sevilla pasa a 07:00, el promedio de 18 y 22 minutos.
  - Rechazo: Ismael (estudiante) intenta iniciar un registro. Se rechaza por «solo un chofer o un administrador puede usar el modo registro».
  - Rechazo: Sebastian marca otra parada a 20 m de Sevilla. Se rechaza por «ya marcaste una parada a menos de 50 m» y no se guarda.
  - Límite: sin señal, la marca de Sevilla se envía dos veces. Se guarda una sola vez.

## 4. Requisitos de calidad

### BUS-RC-01 — El rechazo muestra la causa concreta

- Estado: **[PROPUESTA]** del equipo.
- Requisito: cada rechazo nombra su causa, con los mensajes de este documento. Un mensaje genérico como «Error» no cumple.

### BUS-RC-02 — Una consulta no modifica datos

- Estado: **[PROPUESTA]** del equipo.
- Requisito: ver rutas, el mapa, los pagos o los chats no crea, cambia ni borra nada en la BD.

### BUS-RC-03 — Un rechazo no deja la operación a medias

- Estado: **[PROPUESTA]** del equipo.
- Requisito: cuando una operación se rechaza, los datos quedan como estaban. En los créditos, un cobro, una devolución o un retiro se guardan completos o no se guardan, y un reintento no duplica el movimiento (RF-16).

### BUS-RC-04 — Lo simulado está identificado

- Estado: **[ACUERDO]** (PO13).
- Requisito: todo lo simulado lleva la marca [SIMULADO] en la documentación y está aislado en el código, para reemplazarlo sin tocar las reglas.

### BUS-RC-05 — Interfaz cuidada en celular y computadora

- Estado: **[ACUERDO]** (PO13).
- Requisito: las pantallas se ven bien en celular y en computadora, con la identidad de la UPB (inicio de sesión al estilo UPBnet) y un uso tipo Uber: mapa a pantalla completa y tarjetas que suben desde abajo.

## 5. Restricciones

| ID | Restricción | Estado |
|---|---|---|
| BUS-RT-01 | El servidor se hace con Django y Django REST Framework; las reglas de negocio, en Python | **[ACUERDO]** (PO13) |
| BUS-RT-02 | La persistencia usa SQLite en desarrollo y pruebas; en el hosting usa PostgreSQL porque el disco del contenedor es efímero (C-27) | **[ACUERDO]** (PO13, ajustado por T22) |
| BUS-RT-03 | La interfaz se hace con React y Tailwind CSS, como aplicación aparte que consume la API | **[ACUERDO]** (PO13) |
| BUS-RT-04 | El tiempo real usa WebSockets (Django Channels) | **[ACUERDO]** (PO13) |
| BUS-RT-05 | La sesión se mantiene con la cookie de Django y protección CSRF | **[ACUERDO]** (PO13) |
| BUS-RT-06 | El mapa usa Leaflet con OpenStreetMap | **[ACUERDO]** (PO13) |
| BUS-RT-07 | Todas las fechas y horas se interpretan en America/La_Paz | **[ACUERDO]** (PO13) |
| BUS-RT-08 | Solo se usan servicios gratuitos, incluido el hosting | **[ACUERDO]** (PO13) |
| BUS-RT-09 | Las pruebas del servidor (pytest) y las de la interfaz (Vitest) están separadas | **[ACUERDO]** (PO13) |

## 5.1 Resumen de casos límite

| Requisito | Límite | Resultado |
|---|---|---|
| RF-09 | El bus llega a la parada siguiente y el estudiante no subió ni canceló | El aviso queda como «no se presentó» **[PROVISIONAL]** (P-33) |
| RF-14 | La ubicación del estudiante sigue al bus una sola vez | Sigue Confirmado: hacen falta dos ubicaciones seguidas **[PROVISIONAL]** (P-33) |
| RF-11 | El bus pasa a 50 m exactos de la parada | No cuenta: debe ser menos de la distancia de llegada, que empieza en 50 m y se calibra (C-34) |
| RF-13 | El bus está a 500 m exactos | Se avisa (a 501 m no) |
| RF-15 | Recarga de 5 Bs | Se acepta (4 o 12 se rechazan) |
| RF-16 | Paga con 5 créditos exactos | Se acepta y queda en 0 (con 4 se rechaza: paga en efectivo) |
| RF-18 | Retira exactamente todo su saldo | Se acepta; queda en 0 |
| RF-21 | Mueve el recorrido 1 m | También queda Pendiente: todo cambio pide aprobación (C-32) |
| RF-22 | 15 confirmados exactos | No hay aviso (con 14 sí) |
| RF-23 | Una marca a 50 m exactos de una parada que ya existe | Se crea una parada nueva: para contar como la misma debe estar a menos de 50 m **[PROVISIONAL]** |
| RF-23 | La misma marca llega dos veces (se reenvió sin señal) | Se guarda una sola vez |
| RF-11 | El bus pasa por la parada a las 07:00:54 | La parada muestra 07:00: se redondea hacia abajo (C-23) |

## 6. Preguntas abiertas para el Product Owner

Mientras no haya respuesta, rige el valor provisional. Las que dependen de una entrevista indican cuál.

| ID | Pregunta | Valor provisional | Afecta |
|---|---|---|---|
| P-01 | ¿Qué códigos y correos reales van en el padrón? ¿El repositorio es público? Respondida (PO18): el repositorio es público; la lista de la clase va en `padron/padron.local.json`, fuera del repositorio, y los correos que no son de la UPB se reemplazan por `<código>@upb.example` (C-20). ENT-07: el código es una secuencia de números única, el correo institucional es `@upb.edu` y un padrón real (código y nombre) se pediría a Sistemas por la jefatura de carrera | En el repositorio y en los tests, los códigos 70001 a 70005 y correos `@upb.example` | RF-01 |
| P-02 | ¿El equipo se sigue presentando como «Grupo 7»? | No se nombra el número de grupo | Encabezados |
| P-03 | ¿La cuenta del chofer lleva el nombre real de Don Iván? Respondida (ENT-01): Don Iván no es el chofer de los ejemplos; contrató al chofer entrevistado y es con quien este coordina el servicio con la UPB | Chofer de ejemplo ficticio: Marco | Ejemplos |
| P-04 | Si el administrador crea y elimina estudiantes, ¿el padrón sigue siendo de solo lectura? | Sí: el padrón no se toca; el administrador crea y elimina cuentas en la BD | RF-01, RF-04 |
| P-05 | «Solo para el primer día se guardan o no»: ¿quién decide que una parada propuesta queda guardada? | Queda guardada cuando el chofer o un administrador la aprueba; mientras tanto vale solo para ese viaje. En el modo registro, la parada nueva del administrador queda aprobada y la del chofer, propuesta (P-28) | RF-10, RF-23 |
| P-06 | ¿A qué hora debe llegar a la U cada horario de ingreso? ¿Y las salidas a su punto final? Respondida en parte (ENT-03): en la mañana, antes de las 7:40. En ENT-07 quedó sin respuesta; se vuelve a preguntar a Recursos Humanos | 06:40 → 07:40; los demás, 60 minutos después de salir | RF-11, RF-12 |
| P-07 | ¿Cuántos metros son «2 cuadras»? ¿Quién decide qué es «cambio de avenida»? Respondida (PO25, lo decide el equipo): 200 m para que una parada propuesta esté sobre la ruta (RF-10). En RF-21 ya no hace falta un umbral, porque todo cambio pide aprobación (C-32) | 200 m | RF-10, RF-21 |
| P-08 | «Hablar de impuestos»: ¿se refiere a facturar los pagos o a una sanción por no presentarse? Respondida en parte (ENT-01): el chofer recibe el dinero y la empresa entrega la factura. Falta saber si habrá una sanción por no presentarse | «No se presentó» solo se registra; la app no factura | RF-09, RF-16 |
| P-09 | ¿El estudiante elige las rutas que usa? Eso define su chat de ruta | Sí: elige una o más y puede cambiarlas | RF-20 |
| P-10 | ¿El chat es solo de texto? ¿El administrador puede borrar mensajes? | Solo texto; el administrador puede borrar | RF-19, RF-20 |
| P-11 | ¿Con cuántos viajes se promedia la hora aproximada? | Los últimos 5 | RF-11 |
| P-12 | ¿El retiro del chofer tiene monto mínimo? | No | RF-18 |
| P-13 | ¿El chofer marca «pagó en efectivo» al final de la ruta? Respondida (PO25): sí; al final revisa la lista de comprobantes de su viaje, por código o nombre, y marca a quien pagó en efectivo (C-31) | Sí | RF-16 |
| P-14 | ¿Un administrador puede actuar también como chofer? | No: el chofer es una cuenta aparte | RF-03 |
| P-15 | ¿La recarga tiene monto máximo? | No | RF-15 |
| P-16 | ¿Qué hosting gratuito se usa? Respondida en T22: Render, con servicio web Docker y PostgreSQL gratuitos; HTTPS y WebSocket salen por el mismo dominio | Render; una instancia y un proceso para conservar el canal en memoria (C-27) | RT-08 |
| P-17 | ¿Con cuánta anticipación se avisa al administrador que hay menos de 15? | 30 minutos antes de la salida | RF-22 |
| P-18 | ¿Cuáles son las paradas reales de cada ruta, su orden y sus coordenadas? Respondida en parte (ENT-01): la Ruta Norte pasa por «varios puntos de Sevilla», Petrol y parte de Campos. Faltan el orden, las coordenadas y las demás rutas (ENT-03). Se responde con el modo registro: la primera ruta grabada es la Ruta Sur (REG-01, 25/11); la Ruta Norte y las demás se graban en los viajes siguientes (C-24) | Las paradas de la sección 0, solo en los ejemplos y los tests | RF-05, RF-23 |
| P-19 | El chofer de ENT-01 espera «hasta dos minutos», y como máximo uno más; Don Iván dice «mayormente son 2 minutos» (ENT-03); el docente indicó que el bus no espera. ¿Se da una tolerancia de espera? Respondida (ENT-07): la única condición de la UPB es la hora de llegada a la universidad; el chofer maneja su tiempo para cumplirla | La app no fija una espera: el chofer decide, cuidando la llegada (DOC, ENT-07) | RF-09, RF-12 |
| P-20 | ¿Qué pantalla tiene el bus (sistema y navegador) y le da su ubicación a una página web? ENT-01 dice que la pantalla tiene GPS; Don Iván dice que usan «el GPS del WhatsApp» (ENT-03) | Se asume el celular del chofer; se confirma con una prueba en el bus | RF-07 |
| P-21 | El chofer mencionó una aplicación que «salió para los transportistas». ¿Cuál es y qué hace? Don Iván no la conoce, pero dijo que el próximo año habría una aplicación y «varios cambios sobre el transporte» (ENT-03). Respondida en parte (ENT-07): la UPB permitiría tramos de prueba con una app completamente funcional | Se investiga como referencia; no cambia el alcance | Alcance |
| P-22 | ¿Cuándo se cobra? Hoy, en la salida se paga al subir y en el ingreso de la mañana, al final del viaje (ENT-01). Respondida (PO25): registrar que subió no cobra; el estudiante paga desde la app durante el viaje y el chofer revisa los comprobantes al final, como hoy (C-31) | El estudiante paga con créditos durante el viaje; el efectivo se paga como hoy | RF-14, RF-16 |
| P-23 | Al eliminar una cuenta que tiene viajes o movimientos de créditos, ¿se borra o se desactiva? | Se desactiva, para no perder comprobantes | RF-04 |
| P-24 | Si el chofer ya retiró su saldo y se cancela un viaje, la devolución dejaría su saldo en negativo. ¿Quién la cubre? | Se permite el saldo negativo solo por una devolución, y se compensa con sus próximos cobros | RF-17, RF-18 |
| P-25 | Don Iván dijo que los cambios de ruta los decide la UPB (ENT-03). ¿El chofer deja de aplicar cambios pequeños por su cuenta? Respondida (PO25): sí, todo cambio requiere aprobación (C-32) | Todo cambio queda pendiente | RF-21 |
| P-26 | La empresa factura y la UPB paga «el íntegro de todo el mes» (ENT-03), pero los estudiantes pagan 5 Bs al chofer (GUIA, ENT-01). ¿Cómo se combinan? Respondida (ENT-07): la UPB contrata el servicio tercerizado y la empresa fija la tarifa para que le sea rentable; la UPB prefiere no manejar pagos | Se mantiene el cobro de 5 Bs por viaje, que fija la empresa | RF-15 a RF-18 |
| P-27 | Don Iván nombró 4 rutas habilitadas: Norte, Externa, Sur y 4to Anillo–Urubó (ENT-03). ¿La Ruta Híbrida de la guía sigue activa? ENT-07: las rutas se habilitan cada semestre según los inscritos, sin confirmar la Híbrida | Se cargan las 5 rutas de la guía y la Híbrida se marca para confirmar | RF-05 |
| P-28 | En el modo registro, ¿la parada nueva que graba un chofer queda propuesta hasta que la apruebe un administrador? | Sí: la del chofer queda propuesta y la del administrador, aprobada | RF-10, RF-23 |
| P-29 | Si el túnel HTTPS o el GPS fallan en el viaje de grabación, ¿qué se hace? | Si la página no abre: capturas de Maps con la hora de cada parada. Si abre pero se corta la señal: las marcas esperan en el celular, o se descarga el respaldo y el administrador lo importa | RF-23 |
| P-30 | ¿Se graban también los viajes de salida (de la U al punto final)? ¿Paran en las mismas paradas, en orden inverso? | Se puede grabar cualquier horario; el orden de las paradas sale de los viajes de ingreso y las horas, de cada horario | RF-05, RF-11, RF-23 |
| P-31 | Cuando exista «subió» (RF-14), ¿cada abordaje en una parada cuenta también como un paso para ajustar la hora aproximada? | Sí, a partir de HU-10; mientras tanto, solo cuentan el modo registro y el viaje en vivo | RF-11, RF-14 |
| P-32 | ¿El modo registro debería contar cuántas personas suben en cada parada? | No en el MVP: se anotan aparte, como en REG-01, y sirven para el simulador y para revisar el mínimo de RF-22 | RF-22, RF-23 |
| P-33 | ¿Cuándo da la app por subido a quien comparte su ubicación, y cuándo queda «no se presentó»? | Subió: el bus se alejó más de 100 m de su parada y dos ubicaciones seguidas del estudiante están a menos de 50 m del bus. No se presentó: el bus llegó a la parada siguiente y el estudiante no subió ni canceló | RF-09, RF-14 |
| P-34 | La encargada del servicio pidió saber la cantidad de estudiantes por ruta y la puntualidad de llegada de los buses a la U (ENT-07). ¿Se agrega un reporte con eso? | Fuera del MVP: los datos ya quedan en los avisos, los viajes y los pasos | Alcance |

## 7. Siguiente paso

- Las historias HU-01 a HU-18, sus criterios Dado/Cuando/Entonces, los casos de uso, los estados y la trazabilidad requisito → historia → criterio → test están en [sesion-07-modelos.md](sesion-07-modelos.md). Los criterios de este documento se reutilizan allí con los mismos datos, para que cada test salga de un criterio y no de un detalle del código.
- La base del código (HU-01 a HU-04 y HU-18) entra a la rama `develop` por Pull Request. El diseño de datos y clases va en `sesion-13-14-diseno.md`, dentro de esa misma base.

## 8. Participación y asistencia utilizada

- **Hugo Zuñiga (Product Owner):** respondió las preguntas del 13/11/2026, definió los acuerdos, los valores provisionales y lo que se simula, y aprobó este documento el 26/11/2026 (T01).
- **Andrés Laura Vargas:** revisó los requisitos el 25/11/2026 (T01, issue #1) y propuso aclarar RF-01, calibrar la distancia de RF-11 y guardar un historial de ubicaciones en RF-08.
- **Sebastian Cruz:** revisión pendiente.
- **Asistencia de IA:** se usó Claude (Anthropic) para estudiar la estructura del proyecto de referencia (reserva de salas), ordenar las respuestas del Product Owner, proponer la estructura y redactar el borrador.
- **Hugo Zuñiga (16/11/2026):** hizo las entrevistas ENT-01 y ENT-02.
- **Andrés Laura Vargas (18/11/2026):** hizo la entrevista ENT-03 a Don Iván.
- **Asistencia de IA (16/11/2026):** se usó Claude (Anthropic) para pasar las entrevistas a este documento, cambiar los ejemplos (C-09) y redactar las preguntas P-19 a P-24.
- **Hugo Zuñiga (18/11/2026):** decidió el modo registro en lugar de las capturas de Maps, entregó la lista de la clase para el padrón y pidió correos de ejemplo para quienes no tienen correo de la UPB.
- **Asistencia de IA (18/11/2026):** se usó Claude (Anthropic) para redactar BUS-RF-23, los criterios nuevos de RF-01, RF-02 y RF-04 y las preguntas P-28 a P-31, a partir de las decisiones de Hugo y de la base del código.
- **Sebastian Cruz (25/11/2026):** grabó el primer viaje real, la Ruta Sur (REG-01), y anotó cuántas personas subieron en cada parada.
- **Asistencia de IA (25/11/2026):** se usó Claude (Anthropic) para ajustar RF-11 y RF-23 con lo que mostró ese viaje (C-23) y redactar P-32.
- **Sebastian Cruz (25/11/2026):** eligió Render para T22 y ajustó BUS-RT-02 y P-16 para el despliegue.
- **Asistencia de IA (25/11/2026):** Sebastian usó OpenAI Codex para investigar las restricciones del plan gratuito y documentar C-27.
- **Hugo Zuñiga (25/11/2026, noche):** revisó las historias (T02) y decidió el pago iniciado por el estudiante con revisión de comprobantes, el abordaje automático, que el administrador dé y quite créditos, que todo cambio de ruta pida aprobación y que los viajes simulados no enseñen horas (PO25).
- **Asistencia de IA (25/11/2026, noche):** se usó Claude (Anthropic) para pasar esas decisiones a RF-08, RF-09, RF-14 a RF-16, RF-21 y RF-22, y proponer las distancias del abordaje automático y el momento de «no se presentó» (P-33).
- **Hugo Zuñiga (26/11/2026):** hizo ENT-07 por correo y decidió los cambios de la revisión de T01: aclarar RF-01, calibrar la distancia de RF-11 y no guardar un historial de ubicaciones.
- **Asistencia de IA (26/11/2026):** se usó Claude (Anthropic) para pasar ENT-07 y la revisión de T01 a este documento.
- **Hugo Zuñiga (10/12/2026):** aceptó el recorrido de la Ruta Sur por las calles (C-44) y decidió que un recorrido cambiado en la app no lo reemplace el de las calles (C-45).
- **Asistencia de IA (10/12/2026):** se usó Claude (Anthropic) para comparar la documentación con los Pull Requests de ese día y pasar C-44 y C-45 a RF-05, RF-21 y RF-23.

## 9. Anexo — Datos de la guía de buses (GUIA)

| Sentido | Ruta | Punto de partida | Horarios |
|---|---|---|---|
| Ingreso | Norte | La Fontana Family Club (norte, anillo) | 06:40, 11:00, 13:00, 15:30 |
| Ingreso | Sur | Makro Parque (Av. Makro Parques) | 06:40, 11:00 |
| Ingreso | Externa | Gladymar (Av. Canal Cotoca, 2do anillo) | 06:40 |
| Ingreso | 4to Anillo | Farmacorp (4to anillo, Alemana) | 06:40 |
| Salida | Norte, Sur y Externa | Campus UPB | 12:15, 19:00, 21:15 |
| Salida | 4to Anillo | Campus UPB | 12:15 |
| Salida | Híbrida | Campus UPB | 14:30 |

Normas de uso según la guía: mínimo de 15 estudiantes para que la ruta siga funcionando; 5 Bs cada vez que se usa el bus; no hay tiempo de espera; los estudiantes deben unirse al grupo de su ruta; el bus no se desvía por pedido de un estudiante.
