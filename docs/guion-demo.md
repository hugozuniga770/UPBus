# Guion de la demo: entrega final del 15/12/2026

- Proyecto: UPBus — Buses UPB en tiempo real (UPB Santa Cruz)
- Fecha: 14/12/2026 (al día con la pantalla de T20 el 15/12) · Tarea T24: [#18](https://github.com/hugozuniga770/UPBus/issues/18) · Responsable: Hugo Zuñiga
- Para quién: los tres integrantes, para la entrega final del martes 15/12/2026 en la app publicada (<https://upbus-santa-cruz.onrender.com>).
- Estado: **[PROPUESTA]** hasta el ensayo cronometrado (sección 4). Los tiempos y quién presenta cada parte se ajustan ahí.

## 0. Qué se muestra

En unos 15 minutos **[PROPUESTA]**, la app como la vive un estudiante, un chofer y un administrador, con dos buses:

- **El bus simulado** del panel Demo (T23, [guía del simulador](guia-simulador.md)): recorre la Ruta Sur por las calles en unos 4 minutos y se ve moverse en el mapa sin salir del aula. Un viaje simulado no cambia las horas aproximadas (C-28).
- **El viaje del chofer:** un viaje de verdad de la Ruta Sur, iniciado desde la pantalla del chofer, para mostrar lo que él ve: quién va a subir, el chat, quién subió, los comprobantes y el retiro.

Cada presentador muestra las historias de sus tareas (sección 6 del plan). HU-16 y HU-17 (T20) tienen pantalla desde el 15/12: «Cambios de ruta» en Rutas y «Confirmados» en Mis viajes.

## 1. Antes de empezar

| Cuándo | Quién | Qué |
|---|---|---|
| La noche anterior | Hugo | En GitHub › Actions, la última corrida de `develop` terminó en verde con «Desplegar en Render»: eso es lo que está publicado. El 15/12 no se une nada a `develop`. |
| La noche anterior | Hugo | En **Usuarios**, crear la cuenta «Chofer de la demo» con un correo de ejemplo (`chofer.demo@upbus.example`) y una contraseña inicial que solo sepa el equipo. En `/admin/` › Viajes › Agregar, crear un viaje de la Ruta Sur para ese chofer, con la fecha del 15/12, en estado Programado. |
| La noche anterior | Andrés y Sebastian | Andrés pide una recarga de 10 Bs en **Créditos** y Sebastian la aprueba (la de un administrador la aprueba otro, C-46). Con eso Andrés paga en la demo. |
| 10 minutos antes | Hugo | Abrir la app para despertarla: el plan gratuito de Render se suspende después de 15 minutos sin uso y la primera visita tarda en arrancar. |
| 10 minutos antes | Los tres | Una ventana por cuenta (un perfil de Chrome o una ventana de incógnito cada una): Hugo con la suya (panel Demo), Andrés con la suya, como estudiante (Rutas › Sur), y Sebastian con la del chofer de la demo (Mis viajes). |
| 10 minutos antes | Sebastian | En la ventana del chofer, bloquear la ubicación del sitio (candado de la barra de direcciones › Ubicación › Bloquear). Un viaje real que pasa a menos de 50 m de una parada enseña su hora (C-28), y en el campus el celular o la compu del chofer puede quedar junto a Campus UPB, la última parada: sin ubicación, la demo no cambia las horas aproximadas. |
| 10 minutos antes | Hugo | En **Demo › Simulaciones**, que no haya ninguna en curso. Tener a mano el video de respaldo y el servidor local (sección 3). |

La lista de **Usuarios** y la de comprobantes muestran datos de compañeros (nombre, código y correo). En el proyector se va directo al formulario o a la cuenta del chofer.

## 2. Paso a paso

| Min | Quién | Qué se hace | Qué se dice | Historia |
|---|---|---|---|---|
| 0:00 | Hugo | Abre la app en el proyector | Hoy los buses de la UPB se coordinan por grupos de WhatsApp y se pierde el bus por falta de información. UPBus da el bus en vivo, avisos, chat y pago con créditos, para estudiantes, choferes y administradores. En el MVP se simulan la recarga, el retiro y la ubicación cuando no hay un bus real | — |
| 1:00 | Hugo | En **Registrarse** prueba el código `99999999`: «código no encontrado en el padrón». Después entra con su código o su correo | Solo se registra quien está en el padrón, con su correo de la UPB (C-43) | HU-01, HU-02 |
| 2:00 | Hugo | **Usuarios:** el formulario de crear cuenta y el chofer de la demo | El administrador crea y desactiva choferes y personas | HU-03 |
| 2:30 | Hugo | **Demo:** escenario «Pago desde la app», Ruta Sur, velocidad 10, parada del estudiante Parque Urbano. **Iniciar simulación** | El simulador llama a los mismos servicios que la app: si una regla falla, la simulación también | T23 |
| 3:00 | Andrés | **Rutas › Sur:** la ruta entera con sus paradas y su hora aproximada; el bus simulado se mueve; toca **🚌 Seguir al bus** | Las paradas y sus horas se grabaron en un viaje real con el modo registro el 25/11 (REG-01), y el recorrido va por las calles (C-44) | HU-04, HU-06, HU-18 |
| 4:00 | Andrés | Elige Mercado Ramafa (o una parada más adelante que el bus) y toca **Voy a subir**; comparte su ubicación | El chofer sabe quién espera y en qué parada | HU-07 |
| 4:30 | Andrés | Llega «Tu bus está cerca de Mercado Ramafa». No sube | El aviso llega a 500 m, una sola vez por viaje. Si no sube, cuando el bus llega a la parada siguiente queda «no se presentó» | HU-09, HU-07 |
| 5:30 | Hugo | Lee lo que pasó en el panel: el estudiante de la simulación recargó (lo aprobó otro administrador), subió sin tocar nada y pagó 5 créditos con su comprobante PAGO-…, y el chofer lo ve | La app detecta que subió cuando su ubicación va con el bus y el bus se aleja de la parada | HU-10, HU-11, HU-12 |
| 6:30 | Hugo | **Detener** | Rutas muestra un viaje en curso por ruta: se detiene antes del viaje del chofer | — |
| 7:00 | Sebastian | **Mis viajes › Iniciar viaje** | El chofer inicia su viaje y comparte la ubicación del bus (aquí bloqueada, para no enseñar horas desde el aula) | HU-05 |
| 7:30 | Andrés | **Rutas › Sur:** **Voy a subir** en Banco Ganadero y escribe al chofer en **Chat con el chofer** | Solo puede escribirle quien confirmó que va a subir | HU-07, HU-14 |
| 8:30 | Sebastian | En «Confirmados» ve a Andrés con su parada (la pantalla se actualiza cada 15 s) y, si faltan 30 minutos o menos para la salida del horario, el aviso de mínimo. Ve a Andrés en «Pasajeros del viaje» y su mensaje con nombre y hora; contesta con una respuesta rápida; marca **Subió** | El chofer sabe cuántos confirmaron: con menos de 15, a 30 minutos de la salida, recibe el aviso de mínimo. Contesta sin escribir y sabe quién ya subió | HU-17, HU-10, HU-14 |
| 9:30 | Andrés | **Pagar 5 créditos:** «Pago registrado. Guarda tu comprobante.» | 1 crédito = 1 Bs; sin saldo, el pago se rechaza | HU-12 |
| 10:00 | Sebastian | En «Comprobantes del viaje», el pago de Andrés; lo busca por el ID de su comprobante (PAGO-…). Marca el efectivo de Hugo con su código, en «Si alguien subió sin usar la app». **Terminar viaje.** En **Créditos**, su saldo y **Retirar** | Al final de la ruta, como hoy, el chofer revisa quién pagó, también a quien subió sin la app (C-47). El retiro es simulado y el saldo nunca queda negativo | HU-12, HU-13 |
| 11:00 | Sebastian | En **Rutas**, el chat de la Ruta Sur: escribe un mensaje | Lo ven solo quienes eligieron esa ruta | HU-15 |
| 11:30 | Andrés | Toca el mapa cerca del recorrido (a menos de 200 m) y **Proponer parada**; Hugo la ve pendiente en la lista y la rechaza (si la aprueba, queda de verdad en la Ruta Sur publicada) | Una parada propuesta queda pendiente hasta que un administrador la aprueba o la rechaza | HU-08 |
| 12:30 | Andrés | En la ventana del chofer, **Rutas › Sur › Cambios de ruta:** propone un cambio (por ejemplo, una nota) y queda pendiente; Hugo lo ve y lo rechaza (si lo aprueba, cambia de verdad la Ruta Sur publicada) | Todo cambio de ruta queda pendiente hasta que un administrador lo revisa (C-32); la hora de llegada a la U solo la cambia el administrador | HU-16 |
| 13:00 | Hugo | GitHub: Actions en verde y [trazabilidad](trazabilidad.md) | Los 75 criterios tienen su test; cada Pull Request corre pytest, Vitest y las pruebas de punta a punta, y cuando pasan en `develop` Render despliega solo | T21, T22 |
| 14:00 | Hugo | Cierre y preguntas | Cómo se trabajó (Scrum con sprints de una semana), el costo estimado contra el real ([sesión 15](sesion-15-costos.md)) y lo que quedó para después | — |

Si sobra tiempo, Andrés no paga en el minuto 9:30 y lo hace después de «Terminar viaje», desde **Créditos › Viajes por pagar**: se paga al final, como en el ingreso de la mañana (C-47).

## 3. Si algo falla

| Qué pasa | Qué se hace |
|---|---|
| La app tarda o devuelve 502 al entrar | Está arrancando: esperar. Si pasan 3 minutos **[PROPUESTA]**, seguir con el video de respaldo. |
| El bus simulado no se mueve en Rutas | Recargar la página. Si sigue quieto, **Detener** en el panel y volver a iniciar: corre una simulación a la vez. |
| No llega «Tu bus está cerca» | El bus ya había pasado la parada: elegir otra más adelante en la siguiente simulación. |
| El viaje del chofer no aparece en Mis viajes | Revisar en `/admin/` › Viajes que el viaje sea de esa cuenta y esté Programado. |
| Render no responde | Servidor local ([README](../README.md), sección 4) con el padrón de ejemplo: Hugo `70001`, Sebastian `70002` y Andrés `70003` son administradores, e Ismael `70004` es estudiante. El panel Demo carga la Ruta Sur de REG-01 la primera vez (C-37). |
| El mapa sale con mosaicos «Access blocked» | OpenStreetMap no recibió el Referer. La app lo manda desde el 14/12 (T22): abrir la app en una ventana de incógnito, sin extensiones de privacidad ([guía de despliegue](guia-despliegue.md), sección 5). |
| No hay internet | El video de respaldo: sin internet tampoco carga el mapa de OpenStreetMap. |

## 4. Ensayo cronometrado

Se ensaya con la app publicada, con el reloj en la mano, y se anota aquí. Si pasa de 15 minutos **[PROPUESTA]**, se recorta primero lo de «Si sobra tiempo» y después el chat de la ruta.

| Fecha | Quiénes | Duración | Qué falló | Qué se cambió |
|---|---|---|---|---|
| 26/11/2026 | Andrés | — | El mapa no seguía al bus | El mapa muestra la ruta entera, sigue al bus y centra la parada tocada (PR #39) |
| **[PENDIENTE]** | | | | |

## 5. Video de respaldo

1. Se graba en el ensayo, con la app publicada: de 3 a 4 minutos **[PROPUESTA]** con el bus simulado, «Voy a subir», el aviso de bus cerca, el pago y la pantalla del chofer.
2. En Windows, **Win + Alt + R** graba la ventana del navegador (Xbox Game Bar); OBS Studio sirve para grabar dos ventanas a la vez.
3. Que no se vean la lista de Usuarios ni comprobantes de compañeros: solo las cuentas del equipo y la del chofer de la demo.
4. Se guarda fuera del repositorio (por ejemplo, en el Drive del grupo) y se lleva también en una memoria USB.

## 6. Participación y asistencia utilizada

- **Hugo Zuñiga (14/12/2026):** T24, el guion de la demo, con lo nuevo del pago (C-47) en el minuto 10. Se usó Claude (Anthropic) para escribirlo a partir de las pantallas y las reglas del código; los tiempos y el reparto son una propuesta hasta el ensayo.
- **Hugo Zuñiga (15/12/2026):** HU-16 y HU-17 con la pantalla de T20 en los minutos 8:30 y 12:30, con asistencia de Claude (Anthropic).
