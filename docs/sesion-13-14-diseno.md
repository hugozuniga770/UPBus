# Sesiones 13 y 14 — Diseño: arquitectura, datos y clases

- Proyecto: UPBus — Buses UPB en tiempo real (UPB Santa Cruz)
- Integrantes: Hugo Zuñiga (Product Owner), Andrés Laura Vargas (Scrum Master) y Sebastian Cruz
- Fecha: 18/11/2026 · Actualizado: 14/12/2026 (HU-12, C-47: `GET viajes/<id>/mi-pago`, viajes por pagar en `GET creditos`, el efectivo por código y las reglas `verificar_viaje_que_se_cobra`, `verificar_estudiante_sin_pago` y `verificar_estudiante_por_codigo`). El 11/12/2026 (`CambioDeRuta` y las piezas de HU-16 y HU-17, T20; reglas `verificar_no_es_su_recarga` y `verificar_no_es_su_cuenta` de los créditos, C-46). El 10/12/2026: T23: la regla del simulador `verificar_parada_antes_de_la_ultima`, de los escenarios «He subido» y «Abordaje automático»; el recorrido por las calles en `/rutas` y en la sección 7, C-44 y C-45. El 09/12/2026: HU-12: `PagoDeViaje`, comprobantes, efectivo y devolución, T17. El 08/12/2026: HU-11 y HU-13: la app `creditos` con `Recarga` y `Movimiento`, su API y la pantalla `/creditos`, C-42. El 30/11/2026: corrección de T19 (#37): el chofer recibe por su canal privado el aviso de mensaje directo nuevo y la consulta del historial valida el estudiante. El 27/11/2026: T16 (campos de `AvisoDeSubida`, reglas, rutas y canales de HU-09 y HU-10) y la cámara del mapa en `/rutas`. El 26/11/2026: `AvisoDeSubida` de T14, `Viaje.simulado` de T23 y, en la sección 3, C-28 a C-32; antes, C-23 y C-25 · Sprint 1 · Tarea T03 · Issue: [#3](https://github.com/hugozuniga770/UPBus/issues/3)
- Estado: la sección 2 y las secciones 4 a 6 describen el **código ya construido**. En la sección 3, `Viaje`, `PosicionDeViaje`, `AvisoDeSubida` (con los campos de T16), `PagoDeViaje` (HU-12), `Recarga` y `Movimiento` (HU-11 y HU-13) y `CambioDeRuta` (HU-16) ya están implementados: todos los modelos de las 18 historias.
- Requisitos: [Sesión 6](sesion-06-requisitos.md) · Historias: [Sesión 7](sesion-07-modelos.md) · Secuencias: [diagramas-secuencia.md](diagramas-secuencia.md) · Trazabilidad: [trazabilidad.md](trazabilidad.md)

## 0. Cómo leer este documento

- **FE** es la interfaz (React), **MW** el servidor Django que aplica las reglas, **Padrón** la lista de la universidad y **BD** la base de datos (SQLite local o PostgreSQL en el hosting).
- Quien toma una historia lee la sección 3 para su modelo y la sección 4 para el molde de sus capas. Si cambia algo de lo propuesto, lo corrige aquí y, si era algo acordado, lo anota en [cambios.md](cambios.md).

## 1. Arquitectura FE / MW / Padrón / BD

```mermaid
flowchart LR
    subgraph Navegador["Celular, computadora o pantalla del bus"]
        FE["FE · React 19 con Tailwind 4<br/>Leaflet y OpenStreetMap"]
    end
    subgraph Servidor["MW · Django 6 (ASGI con Daphne)"]
        V["Vistas · DRF"] --> S["Servicios"] --> R["Reglas"]
        C["Canal · Channels"] --> S
    end
    P[("Padrón<br/>archivo JSON de solo lectura")]
    B[("BD · SQLite local<br/>PostgreSQL en Render")]
    FE -- "HTTP JSON /api<br/>cookie de sesión y CSRF" --> V
    FE <-- "WebSocket /ws" --> C
    S --> B
    S -- "solo cuentas/padron.py" --> P
```

| Capa | Qué es | Dónde está |
|---|---|---|
| FE | Las pantallas. Primero el celular: mapa a pantalla completa y tarjetas que suben desde abajo | `frontend/src/` |
| Vistas | Reciben, leen el formato con un serializador, llaman a un servicio y responden JSON | `views.py`, `serializadores.py` |
| Servicios | Orquestan: leen, preguntan a las reglas y guardan, en una transacción | `servicios.py` |
| Reglas | Deciden y rechazan con su causa. No tocan la BD | `reglas.py` |
| Canal | Empuja al instante la ubicación del bus, los avisos y los mensajes | `consumers.py`, `routing.py` |
| Padrón | Lista de personas de la UPB. Solo se lee, y solo desde un módulo | `padron/`, `cuentas/padron.py` |
| BD | Las tablas | `models.py` y `migrations/` |

**En desarrollo**, Vite (puerto 5173) le pasa `/api`, `/admin`, `/static` y `/ws` a Django (puerto 8000), así FE y MW comparten el mismo origen. Para el celular, un túnel HTTPS gratuito apunta a Vite ([guía del modo registro](guia-modo-registro.md)).

**En el despliegue**, un solo contenedor sirve la interfaz compilada, la API y el WebSocket con Django, WhiteNoise y Daphne. Render termina HTTPS y PostgreSQL conserva los datos fuera del disco efímero del contenedor ([guía de despliegue](guia-despliegue.md), C-27).

## 2. Datos que ya existen

```mermaid
erDiagram
    USUARIO ||--o{ REGISTRO_DE_RECORRIDO : graba
    USUARIO ||--o{ PARADA : "crea (si la grabó)"
    RUTA ||--o{ HORARIO : tiene
    RUTA ||--o{ PARADA : tiene
    RUTA ||--o{ REGISTRO_DE_RECORRIDO : "se graba en"
    HORARIO ||--o{ REGISTRO_DE_RECORRIDO : "de"
    REGISTRO_DE_RECORRIDO ||--o{ MARCA_DE_PARADA : tiene
    REGISTRO_DE_RECORRIDO ||--o{ PUNTO_DE_REGISTRO : tiene
    PARADA ||--o{ PASO_POR_PARADA : "registra"
    HORARIO ||--o{ PASO_POR_PARADA : "de"
    MARCA_DE_PARADA }o--|| PARADA : "se une a"
    USUARIO {
        string correo UK
        string codigo UK "vacío en los choferes"
        string nombre
        string rol "estudiante, chofer o administrador"
        bool is_active "eliminar la desactiva"
    }
    RUTA {
        string clave UK "norte, sur, externa, cuarto-anillo, hibrida"
        string nombre
        string punto_de_partida
        json recorrido "lista de [latitud, longitud]"
    }
    HORARIO {
        string sentido "ingreso o salida"
        time salida
        time llegada_limite "07:40 en el ingreso de la mañana"
    }
    PARADA {
        string nombre
        float latitud
        float longitud
        int orden
        string estado "aprobada, propuesta o rechazada"
    }
    REGISTRO_DE_RECORRIDO {
        string id_cliente UK "lo crea el celular"
        string estado "en_curso, terminado o cancelado"
        datetime iniciado_en
    }
    MARCA_DE_PARADA {
        string id_cliente "único en su registro"
        float precision_m
        datetime marcada_en
        float minutos_desde_salida
    }
    PUNTO_DE_REGISTRO {
        string id_cliente "único en su registro"
        datetime tomado_en
    }
    PASO_POR_PARADA {
        float minutos_desde_salida
        datetime ocurrido_en
    }
```

| Modelo | App | Para qué | Restricciones |
|---|---|---|---|
| `Usuario` | cuentas | La cuenta: entra con código o correo (`CodigoOCorreoBackend`) | `correo` y `codigo` únicos. El rol sale del padrón; los choferes los crea un administrador |
| `Ruta` | rutas | Las 5 rutas de la guía, cargadas con `cargar_rutas` | `clave` única |
| `Horario` | rutas | Cada salida de una ruta, de ingreso o de salida | Única por ruta, sentido y hora de salida |
| `Parada` | rutas | Una parada de una ruta, con su estado | Solo las aprobadas las ven todos; el chofer, el administrador y quien la propuso ven también las propuestas (HU-08, C-39). Una propuesta se aprueba o se rechaza; nunca cambia el recorrido |
| `RegistroDeRecorrido` | rutas | Una grabación del modo registro | `id_cliente` único: un reenvío del inicio no crea otro |
| `MarcaDeParada` | rutas | Cada «Parada aquí» | Única por registro e `id_cliente` |
| `PuntoDeRegistro` | rutas | El recorrido grabado | Único por registro e `id_cliente` |
| `PasoPorParada` | rutas | Cada vez que el bus pasó por una parada, con los minutos desde la salida | Lo usan el modo registro y, cuando exista, el viaje en vivo (`registrar_paso`) |

## 3. Datos de las historias y propuestas pendientes

```mermaid
erDiagram
    VIAJE ||--o{ AVISO_DE_SUBIDA : tiene
    VIAJE ||--o{ MENSAJE : "chat directo"
    VIAJE ||--o{ PAGO_DE_VIAJE : recibe
    PAGO_DE_VIAJE ||--o| MOVIMIENTO : "se cobra con"
    RECARGA ||--o| MOVIMIENTO : "suma con"
    RUTA ||--o{ MIEMBRO_DE_RUTA : "tiene"
    RUTA ||--o{ CAMBIO_DE_RUTA : "recibe"
    VIAJE {
        int ruta_id
        int horario_id
        date fecha
        int chofer_id
        string estado "programado, en_curso, terminado o cancelado"
        datetime iniciado_en
        datetime terminado_en
        float ultima_latitud
        float ultima_longitud
        datetime ultima_posicion_en
        bool simulado "T23: no enseña horas (C-28)"
        bool aviso_de_minimo_enviado
    }
    AVISO_DE_SUBIDA {
        int viaje_id
        int estudiante_id
        int parada_id
        string estado "confirmado, a_bordo, cancelado o no_se_presento"
        float ubicacion_latitud "la última que compartió"
        float ubicacion_longitud
        datetime ubicacion_en
        datetime cerrado_en
        bool aviso_cercania_enviado "T16: «Tu bus está cerca» una sola vez"
        bool ubicacion_anterior_cerca_del_bus "T16: abordaje automático"
    }
    PAGO_DE_VIAJE {
        int viaje_id
        int estudiante_id
        int monto "5 créditos"
        string medio "creditos o efectivo"
        string id_cliente UK "para no cobrar dos veces"
        int marcado_por_id "el chofer, si fue en efectivo"
        datetime pagado_en
    }
    RECARGA {
        string id_cliente UK "un reenvío no crea otra"
        int estudiante_id
        int monto "múltiplo de 5, mínimo 5"
        string estado "pendiente, aprobada o rechazada"
        datetime pedida_en
        int revisada_por_id "el administrador que la aprobó o rechazó"
        datetime revisada_en
    }
    MOVIMIENTO {
        int cuenta_id
        string tipo "recarga, pago, devolucion, retiro o ajuste"
        int monto "con signo, nunca 0"
        string motivo "solo en los ajustes"
        int hecho_por_id "quién aprobó, ajustó o retiró"
        int recarga_id "la recarga aprobada"
        string id_cliente UK "retiros y ajustes"
        datetime creado_en
        int viaje_id "HU-12"
        string comprobante UK "HU-12"
    }
    MENSAJE {
        int autor_id
        int viaje_id "o la ruta, en el chat de ruta"
        string texto
        datetime enviado_en
    }
    MIEMBRO_DE_RUTA {
        int usuario_id
    }
    CAMBIO_DE_RUTA {
        int ruta_id
        int horario_id "opcional"
        int propuesto_por_id
        string nombre "opcional, como punto_de_partida y nota"
        json recorrido "opcional"
        time salida "opcional"
        time llegada_limite "solo el administrador"
        string estado "pendiente, aprobado o rechazado"
        int revisado_por_id
    }
```

| Modelo | App | Historia | Notas |
|---|---|---|---|
| `Viaje` y `PosicionDeViaje` | viajes | HU-05, HU-06 | Implementados. `Viaje` guarda la última posición; `PosicionDeViaje.id_cliente` evita duplicar reenvíos. Un chofer tiene un solo viaje en curso. `Viaje.simulado` marca los viajes del simulador (T23), que no enseñan horas (C-28) |
| `AvisoDeSubida` | viajes | HU-07, HU-09, HU-10 | Implementado. Un aviso activo por estudiante y viaje (HU07-CA2). Cuando el bus llega a otra parada, los confirmados en las que ya pasó quedan «no se presentó»; al terminar el viaje, todos los confirmados (P-33). La ubicación del estudiante va en el mismo aviso (`ubicacion_latitud`, `ubicacion_longitud`, `ubicacion_en`): solo la última, y se borra al cancelar, al cerrarse o al terminar el viaje; con T16, también al subir. Con esa ubicación, T16 detecta que subió: el bus a más de 100 m de su parada y dos ubicaciones seguidas a menos de 50 m del bus (P-33). El abordaje es su estado A bordo, lo marque el estudiante, el chofer o la app (C-30); quién lo marcó no se guarda, porque ningún criterio lo pide. Subir no cobra (C-31) |
| `PagoDeViaje` | `creditos` | HU-12 | Uno por estudiante y viaje. Con créditos genera el cobro, el abono al chofer y el comprobante; en efectivo lo marca el chofer, sin movimiento. `id_cliente` único para que un reenvío no cobre dos veces (HU12-CA3) |
| `Recarga` y `Movimiento` | `creditos` | HU-11 y HU-13 (HU-12 suma el pago y la devolución) | Implementados el 08/12/2026 (C-42). Una recarga queda Pendiente hasta que un administrador la aprueba, con su movimiento, o la rechaza. El saldo es la suma de los movimientos; nunca se guarda aparte. Cada cobro, devolución, retiro o ajuste es un movimiento completo o ninguno (RC-03), y quien resta créditos bloquea la cuenta mientras calcula el saldo. La recarga, el retiro y el ajuste llevan `id_cliente`: un reenvío no los repite. El ajuste del administrador lleva su motivo y quién lo hizo, y no deja el saldo en negativo (C-29) |
| `Mensaje` y `MiembroDeRuta` | mensajes | HU-14, HU-15 | Implementados. Solo texto (P-10). Un mensaje directo pertenece a un viaje y a la conversación privada de un estudiante; uno de ruta pertenece a una ruta. `Mensaje.id_cliente` evita duplicar reenvíos y `MiembroDeRuta` guarda la ruta elegida por cada persona |
| `CambioDeRuta` | rutas | HU-16 | Implementado el 10/12/2026 (T20). Todo cambio del chofer queda pendiente hasta que un administrador lo aprueba; los del administrador se aplican directamente (C-32). Solo el administrador cambia la hora de llegada a la U. Al aprobarse cambia la ruta o su horario; un recorrido aprobado ya no lo pisa el de las calles al desplegar (C-45). El aviso de mínimo (HU-17) no tiene modelo: se calcula al consultar los confirmados del viaje |

## 4. Clases y funciones por capa (lo que hay)

| App | Reglas | Servicios | Vistas |
|---|---|---|---|
| `comun` | `Rechazo` (400), `SinPermiso` (403), `NoExiste` (404); `distancia_en_metros`, `distancia_a_recorrido`, `coordenadas_validas`; `ahora`, `a_hora_local` | `leer` (valida un serializador) | `manejar_excepcion` y `falla_csrf`: todo rechazo sale como `{"causa": ...}` |
| `cuentas` | `verificar_persona_en_padron`, `verificar_correo_del_padron`, `verificar_persona_activa`, `verificar_sin_cuenta`, `verificar_contrasenas_iguales`, `verificar_contrasena`, `rol_desde_el_padron`, `verificar_credenciales`, `verificar_es_administrador`, `verificar_rol_valido`, `verificar_correo_libre`, `verificar_codigo_libre`, `verificar_no_es_uno_mismo` | `registrar`, `autenticar`, `listar_cuentas`, `crear_cuenta`, `buscar_cuenta`, `eliminar_cuenta` | `CsrfVista`, `RegistroVista`, `SesionVista`, `UsuariosVista`, `UsuarioVista` |
| `rutas` | `verificar_puede_registrar`, `verificar_horario_de_la_ruta`, `verificar_sin_registro_en_curso`, `verificar_es_su_registro`, `verificar_registro_en_curso`, `verificar_coordenadas`, `verificar_lejos_de_las_otras_marcas`, `verificar_hay_marcas`, `estado_de_una_parada_nueva`, `radio_de_llegada`, `llego_a_la_parada`, `parada_mas_cercana`, `minutos_entre`, `salida_programada`, `promedio_de_los_ultimos`, `hora_aproximada`, `llegada_limite`; de HU-08: `verificar_ruta_con_recorrido`, `verificar_cerca_del_recorrido`, `verificar_lejos_de_paradas_existentes`, `verificar_puede_aprobar_parada`, `verificar_parada_propuesta`; de HU-16: `verificar_puede_modificar_ruta`, `verificar_sin_cambio_llegada_chofer`, `verificar_puede_revisar_cambio`, `verificar_cambio_pendiente` | `listar_rutas`, `ver_ruta`, `paradas_visibles`, `horas_aproximadas`, `registrar_paso`, `reordenar_paradas`, `iniciar_registro`, `marcar_parada`, `agregar_puntos`, `terminar_registro`, `cancelar_registro`, `importar_registro`; de HU-08: `buscar_parada`, `proponer_parada`, `aprobar_parada`, `rechazar_parada`; de HU-16: `buscar_cambio`, `listar_cambios_ruta`, `proponer_cambio_ruta`, `aprobar_cambio_ruta`, `rechazar_cambio_ruta` | `RutasVista`, `RutaVista`, `RegistrosVista`, `RegistroEnCursoVista`, `MarcasVista`, `PuntosVista`, `TerminarRegistroVista`, `CancelarRegistroVista`, `PropuestasParadaVista`, `AprobarParadaVista`, `RechazarParadaVista`, `CambiosRutaVista`, `AprobarCambioRutaVista`, `RechazarCambioRutaVista` |
| `viajes` | `verificar_es_su_viaje`, `verificar_programado`, `verificar_sin_viaje_en_curso`, `verificar_en_curso`, `verificar_cancelable`, `verificar_coordenadas`, `verificar_puede_avisar`, `verificar_viaje_abierto`, `verificar_parada_de_la_ruta`, `verificar_bus_no_paso`, `verificar_sin_aviso_activo`, `verificar_es_su_aviso`, `verificar_aviso_confirmado`, `verificar_puede_ver_avisos`; de T16: `esta_cerca_de_parada`, `va_atrasado`, `verificar_puede_marcar_abordaje`, `verificar_puede_marcar_no_se_presento`, `cumple_abordaje_automatico`; del simulador: `verificar_escenario`, `verificar_velocidad`, `verificar_recorrido`, `verificar_hay_paradas`, `verificar_sin_simulacion_en_curso`, `verificar_parada_antes_de_la_ultima`; de HU-17: `verificar_puede_ver_confirmados`, `evaluar_aviso_minimo` | `listar_viajes`, `buscar_viaje`, `iniciar_viaje`, `terminar_viaje`, `cancelar_viaje`, `registrar_posicion`, `avisar_que_va_a_subir`, `cancelar_aviso`, `compartir_ubicacion`, `avisos_del_viaje`, `aviso_activo_de`, `dejar_de_compartir`, `cerrar_no_presentados`, `cerrar_avisos_del_viaje`, `marcar_a_bordo`, `marcar_no_se_presento`; de HU-17: `confirmados_del_viaje`. En `simulador.py` (T23): `trayecto`, `correr`, `panel`, `iniciar_simulacion`, `detener_simulacion` | Vistas de viajes y posiciones; `ViajeConsumer` entrega posiciones al grupo `viaje_<id>`; `ChoferDelViajeConsumer`, canal privado del chofer; `SimulacionesVista` y `DetenerSimulacionVista`, panel de demo; `ConfirmadosViajeVista` (HU-17) |
| `mensajes` | `verificar_texto`, `verificar_confirmado`, `verificar_chofer_del_viaje`, `verificar_respuesta_rapida`, `verificar_mismo_reenvio`, `verificar_puede_elegir_ruta`, `verificar_es_miembro_de_la_ruta` | `enviar_mensaje_directo`, `mensajes_directos`, `elegir_ruta`, `membresia_de_ruta`, `enviar_mensaje_de_ruta`, `mensajes_de_ruta` | `MensajesDirectosVista` valida también la consulta; `MiembroDeRutaVista`, `MensajesDeRutaVista`; `ChatDirectoConsumer` y `ChatDeRutaConsumer` entregan cada mensaje en su canal privado. Un mensaje del estudiante avisa además por el canal privado del chofer |
| `creditos` | `verificar_puede_recargar`, `verificar_monto_de_recarga`, `verificar_recarga_pendiente`, `verificar_no_es_su_recarga`, `verificar_no_es_su_cuenta` (C-46), `verificar_motivo`, `verificar_monto_del_ajuste`, `verificar_saldo_suficiente`, `verificar_saldo_para_pagar`, `verificar_es_chofer`, `verificar_monto_del_retiro`, `verificar_mismo_reenvio`, `verificar_estudiante`, `verificar_viaje_que_se_cobra` (C-47), `verificar_no_pago_antes`, `verificar_pago_en_efectivo`, `verificar_estudiante_sin_pago`, `verificar_estudiante_por_codigo` y `verificar_pasajero_pendiente` (C-47); usa `verificar_es_administrador` de `cuentas` | `saldo_de`, `resumen`, `pedir_recarga`, `recargas_pendientes`, `aprobar_recarga`, `rechazar_recarga`, `ajustar`, `retirar`, `pagar_viaje`, `mi_pago_del_viaje`, `viajes_por_pagar`, `pagos_del_viaje`, `marcar_pago_en_efectivo`, `devolver_pagos_de_viaje` | `CreditosVista`, `RecargasVista`, `AprobarRecargaVista`, `RechazarRecargaVista`, `AjustesVista`, `RetirosVista`, `PagosDelViajeVista`, `MiPagoVista`, `PagoEnEfectivoVista` |

Comandos: `importar_padron` (cuentas), `cargar_rutas` e `importar_registro` (rutas), `simular` (viajes, T23).

## 5. API

Todas las rutas empiezan con `/api/` y responden JSON. Toda escritura lleva el token CSRF en la cabecera `X-CSRFToken`.

| Método y ruta | Quién | Qué hace | Historia |
|---|---|---|---|
| `GET sesion/csrf` | Cualquiera | Entrega la cookie CSRF | HU-01, HU-02 |
| `POST registro` | Persona del padrón | Crea la cuenta y deja la sesión abierta | HU-01 |
| `GET sesion` | Cualquiera | Quién está dentro (`usuario` o `null`) | HU-02 |
| `POST sesion` | Cualquiera | Entra con código o correo y contraseña | HU-02 |
| `DELETE sesion` | Con sesión | Cierra la sesión | HU-02 |
| `GET usuarios` · `POST usuarios` | Administrador | Lista las cuentas · crea una | HU-03 |
| `DELETE usuarios/<id>` | Administrador | Desactiva la cuenta | HU-03 |
| `GET rutas` | Con sesión | Las rutas con sus horarios | HU-04 |
| `GET rutas/<id>?horario=<id>` | Con sesión | La ruta con recorrido, paradas y hora aproximada | HU-04 |
| `POST rutas/<id>/paradas` | Con sesión | Propone una parada a menos de 200 m del recorrido; queda propuesta | HU-08 |
| `POST paradas/<id>/aprobar` · `POST paradas/<id>/rechazar` | Administrador | Aprueba o rechaza una parada propuesta, también las que grabó un chofer | HU-08 |
| `GET viajes?ruta=<id>&estado=en_curso` | Con sesión | Lista los viajes visibles; para estudiantes, solo los que están en curso | HU-05, HU-06 |
| `GET viajes/<id>` | Con sesión | Detalle, última posición conocida y paradas activas del viaje (alguien con «Voy a subir» que comparte su ubicación) | HU-06, HU-08 |
| `POST viajes/<id>/iniciar` · `POST viajes/<id>/terminar` | Chofer asignado | Cambia el estado y guarda la hora de inicio o fin | HU-05 |
| `POST viajes/<id>/posiciones` | Chofer asignado | Guarda una posición única, registra pasos cercanos y la publica por WebSocket | HU-06 |
| `POST viajes/<id>/avisos` · `GET viajes/<id>/avisos` | Estudiante o administrador · chofer del viaje o administrador | Avisa «Voy a subir» · lista quién va a subir, con su ubicación | HU-07 |
| `GET viajes/<id>/mi-aviso` | Con sesión | El aviso activo de quien pregunta, si tiene | HU-07 |
| `POST avisos/<id>/cancelar` · `POST avisos/<id>/ubicacion` | El estudiante del aviso | Cancela mientras el bus no pasó · comparte su ubicación | HU-07 |
| `POST avisos/<id>/subio` | El estudiante del aviso, el chofer del viaje o un administrador | Queda A bordo y deja de compartir su ubicación; no cobra (C-31) | HU-10, HU07-CA6 |
| `POST avisos/<id>/no-se-presento` | El chofer del viaje o un administrador | El aviso queda «no se presentó» | HU-10 |
| `GET creditos` | Con sesión | Saldo, últimos movimientos y recargas de quien consulta, y sus viajes por pagar: los terminados en que subió y no pagó (C-47) | HU-11 a HU-13 |
| `POST recargas` · `GET recargas` | Estudiante o administrador · administrador | Pide una recarga, que queda Pendiente; `id_cliente` evita duplicados · lista las recargas pendientes | HU-11 |
| `POST recargas/<id>/aprobar` · `POST recargas/<id>/rechazar` | Administrador | Aprueba una recarga pendiente, que suma sus créditos con un movimiento, o la rechaza | HU-11 |
| `POST ajustes` | Administrador | Da (monto positivo) o quita (negativo) créditos a una cuenta, con un motivo; nunca deja el saldo en negativo; `id_cliente` evita duplicados | HU-11 (C-29) |
| `POST retiros` | Chofer | Retira todo o parte de su saldo (simulado); nunca lo deja en negativo; `id_cliente` evita duplicados | HU-13 |
| `POST viajes/<id>/pagos` | Estudiante o administrador como estudiante | Cobra 5 créditos durante el viaje o con el viaje Terminado (C-47), abona al chofer y devuelve un comprobante; el `id_cliente` hace idempotente el reenvío | HU-12 |
| `GET viajes/<id>/mi-pago` | Con sesión | El comprobante de quien pregunta en ese viaje, o `null` si no pagó (C-47) | HU-12 |
| `GET viajes/<id>/pagos` · `POST viajes/<id>/pagos/efectivo` | Chofer del viaje o administrador | Lista y filtra comprobantes con total, por código, nombre, correo o ID del comprobante · marca un pago en efectivo sin movimiento de créditos: con `estudiante`, a quien avisó «Voy a subir»; con `codigo`, a quien subió sin la app (C-47) | HU-12 |
| `POST viajes/<id>/cancelar` | Chofer asignado | Cancela el viaje y devuelve los pagos hechos con créditos | HU-12 |
| `GET` · `POST viajes/<id>/mensajes` | Estudiante confirmado · chofer asignado | Historial privado (la consulta valida el ID del estudiante) · envía texto o una respuesta rápida; `id_cliente` evita duplicados | HU-14 |
| `GET` · `POST rutas/<id>/miembro` | Con sesión · estudiante o administrador | Consulta si puede entrar · elige la ruta | HU-15 |
| `GET` · `POST rutas/<id>/mensajes` | Miembro, chofer de la ruta o administrador | Historial · envía un mensaje de texto; `id_cliente` evita duplicados | HU-15 |
| `POST registros` | Chofer o administrador | Inicia un registro | HU-18 |
| `GET registros/en-curso` | Chofer o administrador | El registro sin terminar, si hay | HU-18 |
| `POST registros/<id>/marcas` | Quien graba | Guarda una marca; un reenvío no duplica | HU-18 |
| `POST registros/<id>/puntos` | Quien graba | Guarda puntos del recorrido | HU-18 |
| `POST registros/<id>/terminar` | Quien graba | Crea o une paradas y recalcula horas | HU-18 |
| `POST registros/<id>/cancelar` | Quien graba | Cancela sin crear nada | HU-18 |
| `ws/viajes/<id>/` (WebSocket) | Cualquiera desde la app (solo se valida el origen; la posición del bus no es un dato personal) | Canal que confirma la conexión y entrega la posición del bus; también «Tu bus está cerca» y «a bordo», con el id del aviso y sin datos de la persona: cada estudiante reconoce el suyo | HU-06, HU-09, HU-10 |
| `ws/viajes/<id>/chofer/` (WebSocket) | Chofer del viaje o administrador | Canal privado: «Ismael va a subir en Sevilla», avisos cerrados, ubicaciones, «Ismael: ha subido», «Nadie espera en Sevilla: puedes seguir» y aviso de mensaje directo nuevo (solo el ID, nunca el texto) | HU-07, HU-09, HU-10, HU-14 |
| `ws/mensajes/viajes/<viaje>/<estudiante>/` (WebSocket) | Ese estudiante confirmado o el chofer asignado | Entrega en tiempo real solo la conversación directa indicada | HU-14 |
| `ws/mensajes/rutas/<ruta>/` (WebSocket) | Miembro, chofer de la ruta o administrador | Entrega los mensajes del chat de la ruta | HU-15 |
| `GET simulaciones` · `POST simulaciones` | Administrador | Escenarios y simulaciones corridas · inicia una (202); una a la vez | T23 |
| `POST simulaciones/<id>/detener` | Administrador | Detiene la simulación y termina su viaje | T23 |

## 6. Interfaz

| Ruta | Pantalla | Quién | Historia |
|---|---|---|---|
| `/ingresar` | Iniciar sesión con código o correo | Cualquiera | HU-02 |
| `/registrarse` | Crear la cuenta con el padrón | Persona del padrón | HU-01 |
| `/` | Inicio con tarjetas según el rol; una función que falta puede aparecer como «Próximamente», con su historia | Con sesión | — |
| `/rutas` | Mapa con la ruta entera al elegirla (el recorrido por las calles, como en Google Maps, C-44; en una ruta sin su archivo por las calles, el tramo sin grabar va punteado), las paradas con su hora aproximada y el bus del viaje en curso. «Seguir al bus», o tocar el bus, hace que la cámara lo siga; tocar una parada, en el mapa o en la lista, la centra; «Toda la ruta» la vuelve a mostrar, y arrastrar el mapa deja de seguir al bus. «Voy a subir», «Tu bus está cerca» y «He subido»; chat directo con el chofer y chat de la ruta; proponer una parada tocando el recorrido y, el administrador, aprobarla o rechazarla | Con sesión | HU-04, HU-06 a HU-10, HU-14, HU-15 |
| `/viajes` | Iniciar o terminar el viaje asignado, compartir el GPS del bus, ver quién va a subir, marcarlo «Subió» o «No se presentó», recibir «Nadie espera en …: puedes seguir» y la marca de mensaje nuevo, y responder con botones rápidos | Chofer | HU-05 a HU-07, HU-09, HU-10, HU-14 |
| `/modo-registro` | Grabar paradas y horas con el GPS | Chofer o administrador | HU-18 |
| `/creditos` | Saldo y movimientos. El estudiante pide recargas y ve si están pendientes; el chofer retira su saldo; el administrador aprueba o rechaza recargas y da o quita créditos con un motivo | Con sesión: cada rol ve lo suyo | HU-11, HU-13 |
| `/usuarios` | Crear choferes y personas, y desactivar cuentas | Administrador | HU-03 |
| `/demo` | Panel de demo: correr y detener escenarios del simulador | Administrador | T23 |

Piezas compartidas: `api/cliente.js` (todas las llamadas, el token CSRF y `ErrorApi` con la causa), `sesion/` (quién está dentro y las rutas protegidas por rol), `componentes/` (Boton, Campo, Aviso, Mapa con `recorrido.js`, Plantilla, PantallaDeAcceso, Logo, VoyASubir, AvisosDelViaje, ChatDirecto y ChatDeRuta) y `registro/` (la cola sin señal, el almacenamiento en el celular y el respaldo).

## 7. Decisiones de diseño y su porqué

| Decisión | Por qué |
|---|---|
| Cookie de sesión de Django con CSRF, y no tokens (RT-05) | La interfaz y el servidor comparten origen gracias al proxy de Vite; no hay tokens que guardar en el navegador |
| El padrón se lee solo desde `cuentas/padron.py` | Lo simulado queda aislado (RC-04): cambiar al sistema real de la UPB toca un solo módulo |
| Eliminar una cuenta la desactiva (P-23) | Para no perder viajes ni comprobantes |
| Cada paso guarda los minutos desde la salida programada del horario | Así se promedian viajes distintos y también se aprende si el bus suele salir tarde: con el primer viaje real, contar desde la primera marca adelantaba las horas 6 minutos (C-23) |
| Promedio de los últimos 5 pasos (P-11), redondeado hacia abajo | Reacciona a cambios recientes sin depender de un solo viaje; hacia abajo para que nadie llegue segundos tarde (C-23) |
| Todo lo que manda el celular lleva un `id_cliente` | Sin señal, el celular reintenta; el servidor reconoce el reenvío y no duplica (HU18-CA5) |
| Canal de Channels en memoria | Basta con el único proceso configurado en Render. Si se escala a más de uno, se cambia a Redis |
| SQLite local y PostgreSQL en Render (RT-02, C-27) | SQLite mantiene simple el desarrollo; PostgreSQL evita perder los datos cuando Render reemplaza el contenedor |
| Subir y pagar son dos pasos distintos (C-31) | Así se paga hoy: el chofer revisa los comprobantes al final. Además, el abordaje automático no podría cobrar sin que el estudiante lo pida |
| Los viajes del simulador no guardan pasos (C-28) | Las horas que ve el estudiante salen solo de viajes reales |
| Distancia de llegada configurable (`UPBUS_RADIO_DE_LLEGADA_M`, C-34) | Empieza en 50 m y se calibra con los viajes de prueba sin cambiar el código; la leen las reglas con `radio_de_llegada()` |
| Un grupo WebSocket por viaje y estudiante para el chat directo | Impide que los demás confirmados del mismo viaje reciban una conversación ajena; el chat de ruta sí usa un grupo común para sus miembros |
| El aviso de mensaje directo nuevo reutiliza el canal privado del chofer y lleva solo el ID del estudiante | El chofer se entera con el chat cerrado sin abrir una conexión WebSocket por cada estudiante confirmado; el texto sigue solo en el canal directo de sus dos participantes |
| El mapa mueve la cámara solo cuando se le pide: al elegir la ruta, con «Seguir al bus», al tocar una parada y con «Toda la ruta» | La persona mira otra parte sin que el mapa vuelva solo, y arrastrarlo deja de seguir al bus. Leaflet ignora cualquier movimiento pedido durante una animación de zoom, así que la cámara espera a que termine |
| El recorrido sigue las calles: el grabado se ajusta una vez con OSRM (`ajustar_recorrido`) y se sube como archivo en `rutas/datos/recorridos/` (C-44) | Donde el GPS se cortó o no tomó puntos (REG-01), el bus de la demo ya no atraviesa manzanas, y la app no depende de OSRM mientras corre. Una ruta sin ese archivo sigue con el tramo sin grabar punteado y el simulador va por ahí en línea recta |
| El despliegue usa ese archivo solo si la ruta todavía tiene el recorrido grabado (C-45) | Un recorrido cambiado y aprobado en la app (HU-16) le gana al archivo; si no, volvería al del archivo en el siguiente despliegue sin que nadie se enterara |
| Los créditos van en una app propia, `creditos` (C-42) | La recarga, el ajuste, el retiro y, con HU-12, el pago y la devolución tocan el mismo saldo; separados de `viajes`, cada historia de créditos cambia una sola app |
| El saldo no se guarda: es la suma de los movimientos | No puede desfasarse de su historial, y cada cambio queda con su tipo, su monto y quién lo hizo. Quien resta créditos bloquea la cuenta mientras calcula el saldo (`select_for_update`, efectivo en PostgreSQL), así dos operaciones a la vez no lo dejan en negativo |
| El administrador también puede rechazar una recarga | Para que una recarga que no corresponde no quede pendiente para siempre; rechazada, no suma nada (sesión 7, sección 4) |

## 8. Participación y asistencia utilizada

- **Hugo Zuñiga:** decidió la tecnología (PO13) y aprueba este diseño.
- **Sebastian Cruz:** implementó el diseño de viajes y bus en vivo de T11 (HU-05 y HU-06); mantiene pendiente la revisión de T03.
- **Asistencia de IA:** se usó Claude (Anthropic) para construir la base, describir su diseño y proponer los modelos de la sección 3; el 25/11/2026, para ajustarlos a las decisiones del Product Owner (PO25). Sebastian usó OpenAI Codex para implementar y verificar T11 siguiendo la skill `implementar-historia`.
- **Hugo Zuñiga (25/11/2026):** implementó `AvisoDeSubida`, el canal privado del chofer y las rutas de HU-07 (T14), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (08/12/2026):** diseñó e implementó la app `creditos` (`Recarga`, `Movimiento`, su API y la pantalla `/creditos`) para HU-11 y HU-13 (C-42), con asistencia de Claude (Anthropic).
- **Sebastian Cruz (09/12/2026):** implementó `PagoDeViaje`, pagos, comprobantes, efectivo, devoluciones, API y pantalla de HU-12 (T17), con asistencia de OpenAI Codex y siguiendo `implementar-historia`.
- **Hugo Zuñiga (10/12/2026):** agregó a la sección 4 la regla del simulador `verificar_parada_antes_de_la_ultima` de los escenarios «He subido» y «Abordaje automático» (T23), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (10/12/2026):** pasó a las secciones 6 y 7 el recorrido por las calles (C-44) y que el despliegue no pise un recorrido cambiado en la app (C-45), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (11/12/2026):** agregó a la sección 4 las reglas de C-46 de los créditos, con asistencia de Claude (Anthropic).
- **Andrés Laura Vargas (10/12/2026):** implementó `CambioDeRuta` y las reglas, servicios y vistas de HU-16 y HU-17 (T20).
- **Hugo Zuñiga (11/12/2026):** pasó T20 a las secciones 3 y 4 al unirlo y agregó la hora de llegada que cambia el administrador, con asistencia de Claude (Anthropic).
- **Sebastian Cruz (T22):** preparó el diseño de despliegue en Render con un solo proceso y PostgreSQL.
- **Asistencia de IA (T22):** Sebastian usó OpenAI Codex para implementar y verificar la configuración de despliegue.
- **Sebastian Cruz (T19):** implementó y corrigió tras la revisión `Mensaje`, `MiembroDeRuta`, los servicios, la API, los canales privados y la interfaz de HU-14 y HU-15.
- **Asistencia de IA (T19):** Sebastian usó OpenAI Codex para implementar y verificar los chats siguiendo la skill `implementar-historia`.
- **Hugo Zuñiga (30/11/2026):** unió `develop` en la corrección de T19 (#37) y juntó en las tablas de módulos, API, canales y pantallas lo de T16 y el mapa con esa corrección, con asistencia de Claude (Anthropic).
- **Andrés Laura Vargas (T15 y T16):** implementó las paradas propuestas (HU-08) y el aviso de bus cerca y el registro de quién subió (HU-09, HU-10).
- **Hugo Zuñiga (27/11/2026):** la cámara del mapa de `/rutas` y el tramo sin grabar; puso al día la sección 3 con los campos de T16, con asistencia de Claude (Anthropic).
