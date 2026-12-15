# Trazabilidad: requisito → criterio → test → código

- Proyecto: UPBus — Buses UPB en tiempo real (UPB Santa Cruz)
- Fecha: 18/11/2026 · Actualizado: 15/12/2026 (la pantalla de T20: cambios de ruta en Rutas y confirmados en Mis viajes, con su arreglo). El 14/12/2026 (el mapa en Render: OpenStreetMap recibe el origen de la app y los mosaicos salen de `tile.openstreetmap.org`, T22; antes, lo que pidió la revisión del pago, C-47: HU12-CA1 también con el viaje Terminado y siete pruebas de soporte en pytest y cinco en Vitest; antes, ese día, el escenario «Pago desde la app» del simulador, T23). El 11/12/2026 (T21: HU-16 y HU-17 en verde con T20, los 75 criterios con su test; pruebas de soporte de C-46, la recarga de un administrador la revisa otro, y de la hora de llegada que cambia el administrador). El 10/12/2026: escenarios «He subido» y «Abordaje automático» del simulador, T23; prueba del despliegue automático con el Deploy Hook, T22; prueba de soporte de SQLite con dos escrituras a la vez, T21, y que el despliegue no pise un recorrido cambiado en la app, C-45. El 09/12/2026: HU-12, pago, comprobantes, efectivo y devolución (T17); recorrido por las calles (C-44) y registro con el correo de la UPB cuando el padrón trae el de ejemplo (C-43). El 08/12/2026: HU-11 y HU-13, con sus pruebas de soporte y la de punta a punta de los créditos (C-42). El 30/11/2026: pruebas de soporte de la corrección de T19 (#37). El 27/11/2026: columna «Tipo» de cada criterio (C-41, mediodía); antes, T16 y las pruebas de soporte de la cámara del mapa. El 25/11/2026: C-23, C-25; 75 criterios desde C-29 y C-30 · Tarea T21 (empezada con la base) · Issue: [#16](https://github.com/hugozuniga770/UPBus/issues/16)
- Criterios completos: [Sesión 7](sesion-07-modelos.md) · Requisitos: [Sesión 6](sesion-06-requisitos.md)

## 0. Cómo se mantiene

- Cada criterio de la sesión 7 es un test con el mismo nombre. Cuando una historia se termina, quien la hizo agrega aquí sus filas, en el mismo Pull Request.
- «Tipo» es el tipo del criterio en la sesión 7: funcional, regla de negocio, manejo de errores o no funcional.
- «Código» nombra el servicio, la regla o la vista que cumple el criterio, para encontrarlo rápido.
- Al 11/12/2026 están **los 75 criterios** con su test en verde: las 18 historias completas. No se recortó ninguno (plan, sección 9).

## 1. Criterios con su test (base del código)

| Criterio | Tipo | Requisito | Test de pytest | Código | Prueba de interfaz |
|---|---|---|---|---|---|
| HU01-CA1 | Funcional | RF-01 | `tests/test_hu01_registro.py::test_HU01_CA1_registra_cuenta_con_codigo_y_correo_del_padron` | `cuentas.servicios.registrar` | — |
| HU01-CA2 | Regla de negocio | RF-01 | `tests/test_hu01_registro.py::test_HU01_CA2_rechaza_registro_de_persona_inactiva` | `cuentas.reglas.verificar_persona_activa` | — |
| HU01-CA3 | Manejo de errores | RF-01 | `tests/test_hu01_registro.py::test_HU01_CA3_rechaza_si_las_contrasenas_no_coinciden` | `cuentas.reglas.verificar_contrasenas_iguales` | `frontend/src/paginas/Registrarse.test.jsx` |
| HU01-CA4 | Regla de negocio | RF-01, RF-03 | `tests/test_hu01_registro.py::test_HU01_CA4_la_cuenta_toma_el_rol_de_administrador_del_padron` | `cuentas.reglas.rol_desde_el_padron` | — |
| HU02-CA1 | Funcional | RF-02 | `tests/test_hu02_sesion.py::test_HU02_CA1_entra_con_su_codigo` | `cuentas.backends.CodigoOCorreoBackend` | — |
| HU02-CA2 | Funcional | RF-02 | `tests/test_hu02_sesion.py::test_HU02_CA2_entra_con_su_correo` | `cuentas.backends.buscar_por_identificador` | — |
| HU02-CA3 | No funcional | RF-02 | `tests/test_hu02_sesion.py::test_HU02_CA3_un_solo_mensaje_si_algo_no_coincide` | `cuentas.reglas.verificar_credenciales` | `frontend/src/paginas/IniciarSesion.test.jsx` |
| HU02-CA4 | Funcional | RF-02 | `tests/test_hu02_sesion.py::test_HU02_CA4_al_cerrar_sesion_vuelve_a_pedir_inicio` | `cuentas.views.SesionVista` (DELETE), `comun.respuestas.manejar_excepcion` | — |
| HU03-CA1 | Funcional | RF-04 | `tests/test_hu03_usuarios.py::test_HU03_CA1_el_administrador_crea_la_cuenta_de_un_chofer` | `cuentas.servicios.crear_cuenta` | — |
| HU03-CA2 | Regla de negocio | RF-04 | `tests/test_hu03_usuarios.py::test_HU03_CA2_rechaza_un_correo_que_ya_tiene_cuenta` | `cuentas.reglas.verificar_correo_libre` | — |
| HU03-CA3 | Regla de negocio | RF-03 | `tests/test_hu03_usuarios.py::test_HU03_CA3_un_estudiante_no_puede_crear_cuentas` | `cuentas.reglas.verificar_es_administrador` | — |
| HU03-CA4 | Regla de negocio | RF-04 | `tests/test_hu03_usuarios.py::test_HU03_CA4_eliminar_desactiva_la_cuenta` | `cuentas.servicios.eliminar_cuenta` | — |
| HU04-CA1 | Funcional | RF-05 | `tests/test_hu04_rutas.py::test_HU04_CA1_ve_la_ruta_con_recorrido_paradas_y_horarios` | `rutas.servicios.ver_ruta` | — |
| HU04-CA2 | Regla de negocio | RF-05 | `tests/test_hu04_rutas.py::test_HU04_CA2_el_estudiante_ve_solo_las_paradas_aprobadas` | `rutas.servicios.paradas_visibles` | — |
| HU05-CA1 | Funcional | RF-06 | `tests/test_hu05_viajes.py::test_HU05_CA1_el_chofer_inicia_su_viaje` | `viajes.servicios.iniciar_viaje` | `frontend/src/paginas/Viajes.test.jsx` |
| HU05-CA2 | Regla de negocio | RF-06 | `tests/test_hu05_viajes.py::test_HU05_CA2_rechaza_un_segundo_viaje_en_curso` | `viajes.reglas.verificar_sin_viaje_en_curso` | — |
| HU05-CA3 | Funcional | RF-06 | `tests/test_hu05_viajes.py::test_HU05_CA3_el_chofer_termina_su_viaje` | `viajes.servicios.terminar_viaje`, `frontend/src/paginas/Viajes.jsx` | — |
| HU05-CA4 | Regla de negocio | RF-03, RF-06 | `tests/test_hu05_viajes.py::test_HU05_CA4_rechaza_iniciar_un_viaje_ajeno` | `viajes.reglas.verificar_es_su_viaje` | — |
| HU06-CA1 | Funcional | RF-07 | `tests/test_hu06_bus_en_vivo.py::test_HU06_CA1_la_posicion_del_bus_llega_a_quienes_miran_la_ruta` | `viajes.servicios.registrar_posicion`, `viajes.consumers.ViajeConsumer`, `frontend/src/paginas/Rutas.jsx` | `frontend/src/paginas/Rutas.test.jsx` |
| HU06-CA2 | Manejo de errores | RF-07 | `tests/test_hu06_bus_en_vivo.py::test_HU06_CA2_rechaza_posiciones_de_un_viaje_que_no_esta_en_curso` | `viajes.reglas.verificar_en_curso` | — |
| HU06-CA3 | Regla de negocio | RF-11 | `tests/test_hu06_bus_en_vivo.py::test_HU06_CA3_pasar_a_menos_de_50_m_registra_un_paso` | `viajes.servicios.registrar_posicion`, `rutas.servicios.registrar_paso` | — |
| HU06-CA4 | Regla de negocio | RF-11 | `tests/test_hu06_bus_en_vivo.py::test_HU06_CA4_pasar_a_80_m_no_cuenta_como_llegada` | `rutas.reglas.parada_mas_cercana` | — |
| HU06-CA5 | Manejo de errores | RF-07 | `tests/test_hu06_bus_en_vivo.py::test_HU06_CA5_sin_senal_se_ve_la_ultima_posicion_con_su_hora` | `viajes.serializadores.viaje_a_dict`, `frontend/src/paginas/Rutas.jsx` | — |
| HU07-CA1 | Funcional | RF-09 | `tests/test_hu07_voy_a_subir.py::test_HU07_CA1_avisa_que_va_a_subir` | `viajes.servicios.avisar_que_va_a_subir`, `viajes.consumers.ChoferDelViajeConsumer` | `frontend/src/componentes/VoyASubir.test.jsx` |
| HU07-CA2 | Regla de negocio | RF-09 | `tests/test_hu07_voy_a_subir.py::test_HU07_CA2_rechaza_un_segundo_aviso_en_el_mismo_viaje` | `viajes.reglas.verificar_sin_aviso_activo` | `frontend/src/componentes/VoyASubir.test.jsx` |
| HU07-CA3 | Regla de negocio | RF-09 | `tests/test_hu07_voy_a_subir.py::test_HU07_CA3_si_el_bus_pasa_y_no_subio_queda_no_se_presento` | `viajes.servicios.cerrar_no_presentados` | — |
| HU07-CA4 | Funcional | RF-09 | `tests/test_hu07_voy_a_subir.py::test_HU07_CA4_puede_cancelar_antes_de_que_pase_el_bus` | `viajes.servicios.cancelar_aviso` | — |
| HU07-CA5 | No funcional | RF-08 | `tests/test_hu07_voy_a_subir.py::test_HU07_CA5_el_chofer_ve_la_ubicacion_compartida` | `viajes.servicios.compartir_ubicacion`, `viajes.reglas.verificar_puede_ver_avisos`, `frontend/src/componentes/AvisosDelViaje.jsx` | — |
| HU07-CA6 | No funcional | RF-08 | `tests/test_hu07_voy_a_subir.py::test_HU07_CA6_deja_de_compartir_al_subir` | `viajes.servicios.marcar_a_bordo`, `viajes.servicios.dejar_de_compartir` | — |
| HU07-CA7 | Regla de negocio | RF-03, RF-09 | `tests/test_hu07_voy_a_subir.py::test_HU07_CA7_un_administrador_tambien_puede_avisar` | `viajes.reglas.verificar_puede_avisar` | — |
| HU08-CA1 | Funcional | RF-10 | `tests/test_hu08_paradas_propuestas.py::test_HU08_CA1_propone_una_parada_sobre_la_ruta` | `rutas.servicios.proponer_parada`, `frontend/src/paginas/Rutas.jsx` | `frontend/src/paginas/Rutas.test.jsx` |
| HU08-CA2 | Regla de negocio | RF-10 | `tests/test_hu08_paradas_propuestas.py::test_HU08_CA2_rechaza_una_parada_lejos_del_recorrido` | `rutas.reglas.verificar_cerca_del_recorrido`, `comun.geo.distancia_a_recorrido` | — |
| HU08-CA3 | Regla de negocio | RF-10 | `tests/test_hu08_paradas_propuestas.py::test_HU08_CA3_una_parada_sin_nadie_no_esta_activa` | `viajes.serializadores.viaje_a_dict` (`paradas_activas`) | — |
| HU08-CA4 | Funcional | RF-10 | `tests/test_hu08_paradas_propuestas.py::test_HU08_CA4_el_administrador_aprueba_una_parada_propuesta` | `rutas.servicios.aprobar_parada`, `rutas.reglas.verificar_puede_aprobar_parada`, `rutas.servicios.paradas_visibles` | `frontend/src/paginas/Rutas.test.jsx` |
| HU09-CA1 | Funcional | RF-13 | `tests/test_hu09_aviso_bus_cerca.py::test_HU09_CA1_avisa_cuando_el_bus_esta_a_500_m_o_menos` | `viajes.servicios.registrar_posicion`, `viajes.reglas.esta_cerca_de_parada`, `frontend/src/componentes/VoyASubir.jsx` | — |
| HU09-CA2 | Regla de negocio | RF-13 | `tests/test_hu09_aviso_bus_cerca.py::test_HU09_CA2_no_avisa_a_mas_de_500_m` | `viajes.reglas.esta_cerca_de_parada` | — |
| HU09-CA3 | Regla de negocio | RF-13 | `tests/test_hu09_aviso_bus_cerca.py::test_HU09_CA3_avisa_una_sola_vez_por_viaje` | `viajes.models.AvisoDeSubida.aviso_cercania_enviado` | — |
| HU09-CA4 | Funcional | RF-12 | `tests/test_hu09_aviso_bus_cerca.py::test_HU09_CA4_sugiere_seguir_si_nadie_espera` | `viajes.reglas.va_atrasado`, `frontend/src/componentes/AvisosDelViaje.jsx` | — |
| HU09-CA5 | Regla de negocio | RF-12 | `tests/test_hu09_aviso_bus_cerca.py::test_HU09_CA5_no_sugiere_seguir_si_alguien_viene` | `viajes.servicios.registrar_posicion` | — |
| HU10-CA1 | Funcional | RF-14 | `tests/test_hu10_quien_subio.py::test_HU10_CA1_el_estudiante_registra_que_subio` | `viajes.servicios.marcar_a_bordo`, `viajes.reglas.verificar_puede_marcar_abordaje` | `frontend/src/componentes/VoyASubir.test.jsx` |
| HU10-CA2 | Funcional | RF-14 | `tests/test_hu10_quien_subio.py::test_HU10_CA2_el_chofer_registra_que_subio` | `viajes.servicios.marcar_a_bordo`, `frontend/src/componentes/AvisosDelViaje.jsx` | `frontend/src/componentes/VoyASubir.test.jsx` |
| HU10-CA3 | Manejo de errores | RF-14 | `tests/test_hu10_quien_subio.py::test_HU10_CA3_rechaza_subir_a_un_viaje_terminado` | `viajes.reglas.verificar_viaje_abierto` | — |
| HU10-CA4 | Funcional | RF-14 | `tests/test_hu10_quien_subio.py::test_HU10_CA4_el_chofer_marca_no_se_presento` | `viajes.servicios.marcar_no_se_presento`, `viajes.reglas.verificar_puede_marcar_no_se_presento` | `frontend/src/componentes/VoyASubir.test.jsx` |
| HU10-CA5 | Regla de negocio | RF-14 | `tests/test_hu10_quien_subio.py::test_HU10_CA5_queda_a_bordo_si_avanza_con_el_bus` | `viajes.reglas.cumple_abordaje_automatico`, `viajes.servicios.compartir_ubicacion` | — |
| HU11-CA1 | Funcional | RF-15 | `tests/test_hu11_recarga.py::test_HU11_CA1_la_recarga_aprobada_suma_creditos` | `creditos.servicios.pedir_recarga`, `creditos.servicios.aprobar_recarga`, `creditos.servicios.saldo_de` | `frontend/src/paginas/Creditos.test.jsx` |
| HU11-CA2 | Regla de negocio | RF-15 | `tests/test_hu11_recarga.py::test_HU11_CA2_rechaza_un_monto_que_no_es_multiplo_de_5` | `creditos.reglas.verificar_monto_de_recarga` | `frontend/src/paginas/Creditos.test.jsx` |
| HU11-CA3 | Regla de negocio | RF-15 | `tests/test_hu11_recarga.py::test_HU11_CA3_acepta_el_minimo_de_5` | `creditos.reglas.verificar_monto_de_recarga` | — |
| HU11-CA4 | Regla de negocio | RF-15 | `tests/test_hu11_recarga.py::test_HU11_CA4_solo_el_administrador_aprueba` | `creditos.reglas.verificar_es_administrador`, `creditos.servicios.aprobar_recarga` | — |
| HU11-CA5 | Funcional | RF-15 | `tests/test_hu11_recarga.py::test_HU11_CA5_el_administrador_da_y_quita_creditos` | `creditos.servicios.ajustar`, `creditos.reglas.verificar_saldo_suficiente` | — |
| HU12-CA1 | Funcional | RF-16 | `tests/test_hu12_pago.py::test_HU12_CA1_paga_el_viaje_con_5_creditos` (con el viaje En curso y Terminado, C-47) | `creditos.servicios.pagar_viaje`, `creditos.reglas.verificar_viaje_que_se_cobra`, `creditos.models.PagoDeViaje`, `creditos.serializadores.pago_a_dict` | `frontend/src/paginas/Rutas.test.jsx`, `frontend/src/componentes/PagosDelViaje.test.jsx` |
| HU12-CA2 | Manejo de errores | RF-16 | `tests/test_hu12_pago.py::test_HU12_CA2_sin_saldo_paga_en_efectivo` | `creditos.reglas.verificar_saldo_para_pagar` | — |
| HU12-CA3 | Regla de negocio | RF-16 | `tests/test_hu12_pago.py::test_HU12_CA3_un_mismo_pago_se_cobra_una_vez` | `creditos.servicios.pagar_viaje`, `creditos.reglas.verificar_mismo_reenvio` | — |
| HU12-CA4 | Funcional | RF-16 | `tests/test_hu12_pago.py::test_HU12_CA4_el_chofer_ve_los_pagos_de_su_viaje` | `creditos.servicios.pagos_del_viaje`, `frontend/src/componentes/PagosDelViaje.jsx` | `frontend/src/componentes/PagosDelViaje.test.jsx` |
| HU12-CA5 | Funcional | RF-16 | `tests/test_hu12_pago.py::test_HU12_CA5_el_chofer_marca_que_pago_en_efectivo` | `creditos.servicios.marcar_pago_en_efectivo` | `frontend/src/componentes/PagosDelViaje.test.jsx` |
| HU12-CA6 | Regla de negocio | RF-17 | `tests/test_hu12_pago.py::test_HU12_CA6_devuelve_los_creditos_si_se_cancela_el_viaje` | `viajes.servicios.cancelar_viaje`, `creditos.servicios.devolver_pagos_de_viaje` | — |
| HU13-CA1 | Funcional | RF-18 | `tests/test_hu13_retiro.py::test_HU13_CA1_retira_todo_su_saldo` | `creditos.servicios.retirar` | `frontend/src/paginas/Creditos.test.jsx` |
| HU13-CA2 | Manejo de errores | RF-18 | `tests/test_hu13_retiro.py::test_HU13_CA2_rechaza_un_retiro_mayor_al_saldo` | `creditos.reglas.verificar_saldo_suficiente`, `creditos.servicios.retirar` | `frontend/src/paginas/Creditos.test.jsx` |
| HU14-CA1 | Funcional | RF-19 | `tests/test_hu14_chat_directo.py::test_HU14_CA1_el_confirmado_le_escribe_al_chofer` | `mensajes.servicios.enviar_mensaje_directo`, `mensajes.consumers.ChatDirectoConsumer` | `frontend/src/componentes/ChatDirecto.test.jsx` |
| HU14-CA2 | Regla de negocio | RF-19 | `tests/test_hu14_chat_directo.py::test_HU14_CA2_rechaza_escribir_sin_estar_en_el_viaje` | `mensajes.reglas.verificar_confirmado` | `frontend/src/componentes/ChatDirecto.test.jsx` |
| HU14-CA3 | No funcional | RF-19 | `tests/test_hu14_chat_directo.py::test_HU14_CA3_el_chofer_responde_con_una_respuesta_rapida` | `mensajes.reglas.verificar_respuesta_rapida`, `mensajes.servicios.enviar_mensaje_directo` | `frontend/src/componentes/ChatDirecto.test.jsx` |
| HU15-CA1 | Funcional | RF-20 | `tests/test_hu15_chat_de_ruta.py::test_HU15_CA1_el_miembro_escribe_en_el_chat_de_su_ruta` | `mensajes.servicios.elegir_ruta`, `mensajes.servicios.enviar_mensaje_de_ruta`, `mensajes.consumers.ChatDeRutaConsumer` | `frontend/src/componentes/ChatDeRuta.test.jsx` |
| HU15-CA2 | Regla de negocio | RF-20 | `tests/test_hu15_chat_de_ruta.py::test_HU15_CA2_rechaza_escribir_en_una_ruta_ajena` | `mensajes.reglas.verificar_es_miembro_de_la_ruta` | `frontend/src/componentes/ChatDeRuta.test.jsx` |
| HU16-CA1 | Regla de negocio | RF-21 | `tests/test_hu16_modificar_ruta.py::test_HU16_CA1_todo_cambio_queda_pendiente` | `rutas.servicios.proponer_cambio_ruta`, `rutas.models.CambioDeRuta` | — |
| HU16-CA2 | Funcional | RF-21 | `tests/test_hu16_modificar_ruta.py::test_HU16_CA2_el_administrador_aprueba_el_cambio` | `rutas.servicios.aprobar_cambio_ruta` | — |
| HU16-CA3 | Regla de negocio | RF-21 | `tests/test_hu16_modificar_ruta.py::test_HU16_CA3_el_chofer_no_cambia_la_hora_de_llegada` | `rutas.reglas.verificar_sin_cambio_llegada_chofer` | — |
| HU16-CA4 | Regla de negocio | RF-21, RF-03 | `tests/test_hu16_modificar_ruta.py::test_HU16_CA4_un_estudiante_no_modifica_rutas` | `rutas.reglas.verificar_puede_modificar_ruta` | — |
| HU17-CA1 | Funcional | RF-22 | `tests/test_hu17_aviso_minimo.py::test_HU17_CA1_avisa_si_faltan_estudiantes_30_minutos_antes` | `viajes.servicios.confirmados_del_viaje`, `viajes.reglas.evaluar_aviso_minimo` | — |
| HU17-CA2 | Regla de negocio | RF-22 | `tests/test_hu17_aviso_minimo.py::test_HU17_CA2_no_avisa_con_15_confirmados` | `viajes.reglas.evaluar_aviso_minimo` | — |
| HU17-CA3 | Funcional | RF-22 | `tests/test_hu17_aviso_minimo.py::test_HU17_CA3_el_chofer_ve_cuantos_confirmaron` | `viajes.servicios.confirmados_del_viaje`, `viajes.views.ConfirmadosViajeVista` | — |
| HU17-CA4 | Regla de negocio | RF-03 | `tests/test_hu17_aviso_minimo.py::test_HU17_CA4_rechaza_ver_los_confirmados_de_un_viaje_ajeno` | `viajes.reglas.verificar_puede_ver_confirmados` | — |
| HU18-CA1 | Funcional | RF-23, RF-11 | `tests/test_hu18_modo_registro.py::test_HU18_CA1_el_primer_registro_crea_las_paradas_y_sus_horas` | `rutas.servicios.terminar_registro`, `rutas.reglas.hora_aproximada` | — |
| HU18-CA2 | Regla de negocio | RF-23, RF-11 | `tests/test_hu18_modo_registro.py::test_HU18_CA2_un_segundo_registro_ajusta_la_hora_sin_duplicar_la_parada` | `rutas.reglas.parada_mas_cercana`, `rutas.reglas.salida_programada`, `rutas.servicios.minutos_aprendidos` | — |
| HU18-CA3 | Regla de negocio | RF-23 | `tests/test_hu18_modo_registro.py::test_HU18_CA3_un_estudiante_no_puede_usar_el_modo_registro` | `rutas.reglas.verificar_puede_registrar` | — |
| HU18-CA4 | Manejo de errores | RF-23 | `tests/test_hu18_modo_registro.py::test_HU18_CA4_rechaza_una_marca_a_menos_de_50_m_de_otra` | `rutas.reglas.verificar_lejos_de_las_otras_marcas` | — |
| HU18-CA5 | No funcional | RF-23 | `tests/test_hu18_modo_registro.py::test_HU18_CA5_una_marca_reenviada_se_guarda_una_sola_vez` | `rutas.servicios.marcar_parada` | `frontend/src/registro/cola.test.js` |

## 2. Pruebas de soporte

No son criterios: prueban herramientas que usan las historias.

| Prueba | Qué comprueba |
|---|---|
| `tests/test_soporte.py::test_importar_padron_reemplaza_los_correos_que_no_son_de_la_upb` | `importar_padron` lee la lista con el formato de la de la clase y cambia los correos que no son de la UPB por `<código>@upb.example` |
| `tests/test_soporte.py::test_importar_un_respaldo_del_modo_registro` | `importar_registro` carga un respaldo y rechaza cargarlo dos veces |
| `tests/test_soporte.py::test_el_registro_real_de_la_ruta_sur_da_las_horas_observadas` | Con el respaldo real de la Ruta Sur (REG-01), la app muestra las horas que se vieron en el bus (C-23) |
| `tests/test_soporte.py::test_la_distancia_de_llegada_se_calibra_sin_cambiar_el_codigo` | La distancia de llegada empieza en 50 m y se calibra con `UPBUS_RADIO_DE_LLEGADA_M`, también para las marcas del modo registro (C-34) |
| `tests/test_soporte.py::test_el_websocket_del_viaje_confirma_la_conexion` | El canal `ws/viajes/<id>/` conecta (base de HU-06) |
| `tests/test_hu09_aviso_bus_cerca.py::test_no_sugiere_seguir_si_el_bus_va_a_tiempo` | La sugerencia de seguir solo sale cuando el bus pasó la hora aproximada de la parada (RF-12, C-40) |
| `tests/test_hu14_chat_directo.py::test_el_websocket_directo_solo_acepta_a_los_participantes` | El canal directo acepta al estudiante confirmado y rechaza a otra persona |
| `tests/test_hu14_chat_directo.py::test_el_mensaje_del_estudiante_avisa_al_chofer_aunque_el_chat_este_cerrado` | El canal privado del viaje avisa al chofer de un mensaje directo aunque no tenga abierta esa conversación |
| `tests/test_hu14_chat_directo.py::test_el_get_rechaza_un_estudiante_que_no_es_un_id` | La consulta del historial valida `estudiante` antes de buscarlo y responde 400 con su causa |
| `tests/test_hu15_chat_de_ruta.py::test_el_websocket_de_ruta_solo_acepta_a_sus_miembros` | El canal de ruta acepta a sus miembros y rechaza a quien eligió otra ruta |
| `tests/test_hu07_voy_a_subir.py::test_al_terminar_el_viaje_nadie_sigue_esperando_ni_compartiendo` | Completa HU05-CA3: al terminar el viaje, los avisos confirmados quedan «no se presentó» y se borran las ubicaciones |
| `tests/test_soporte.py::test_el_administrador_puede_programar_viajes_desde_el_panel` | El panel de Django permite listar y filtrar los viajes que programa el administrador |
| `tests/test_simulador.py` (21 pruebas) | El simulador de T23 recorre la ruta con los mismos servicios de la app y se detiene en cada parada; con la Ruta Sur grabada, «no se presenta» funciona y las horas aproximadas no cambian (C-28); el estudiante toca «He subido» cuando llega el bus, o sube sin tocar nada y la app lo detecta antes de la parada siguiente (HU10-CA5), también en la Ruta Sur; en el escenario del pago, ya a bordo paga 5 créditos desde la app y el chofer ve su comprobante, y si no le alcanza el saldo antes pide una recarga que aprueba el administrador de la simulación (HU-11, HU-12); para subir, su parada tiene que ser antes de la última; el panel solo lo usa el administrador, corre una simulación a la vez y la puede detener; si la ruta no tiene recorrido, el panel carga el grabado en el repositorio (C-37) |
| `frontend/src/api/cliente.test.js` (3 pruebas) | El cliente manda el token CSRF, entrega la causa del rechazo y marca la falta de señal como error de red |
| `frontend/src/paginas/Viajes.test.jsx` (2 pruebas de soporte) | Mientras el chofer viaja, mantiene la pantalla encendida y limita los envíos del GPS por tiempo y distancia |
| `frontend/src/registro/respaldo.test.js` (2 pruebas) | El respaldo no lleva datos de quien graba (C-25), deja fuera las marcas rechazadas y se nombra por ruta, horario y fecha |
| `frontend/src/registro/cola.test.js` (2 pruebas más) | Sin señal la cola conserva todo y lo envía en orden; lo que el servidor rechaza sale de la cola con su causa |
| `tests/test_despliegue.py::test_T22_database_url_configura_postgresql` | El hosting toma PostgreSQL desde `DATABASE_URL` sin cambiar el uso local de SQLite |
| `tests/test_despliegue.py::test_T22_django_entrega_la_interfaz_compilada` | Django entrega la aplicación React en rutas del navegador como `/rutas` |
| `tests/test_despliegue.py::test_T22_render_no_incluye_secretos_y_arranca_con_asgi` | El plan gratuito no contiene secretos y el contenedor arranca la aplicación ASGI con Daphne |
| `tests/test_despliegue.py::test_T22_produccion_registra_errores_y_desarrollo_usa_finders` | Los errores de Django llegan a la consola de Render y WhiteNoise usa los buscadores locales solo en desarrollo |
| `tests/test_despliegue.py::test_T22_despliega_en_render_solo_si_pasan_las_pruebas_en_develop` | La integración continua llama al Deploy Hook de Render solo en `develop` y después de las tres pruebas, y la URL del hook no está en el repositorio |
| `tests/test_despliegue.py::test_T22_openstreetmap_sabe_desde_que_app_se_piden_los_mosaicos` | Django responde con `Referrer-Policy: strict-origin-when-cross-origin`: el navegador le manda a OpenStreetMap solo el origen de la app y el mapa no sale «Access blocked» en Render |
| `frontend/src/componentes/Mapa.test.jsx` (1 prueba de soporte, T22) | El mapa pide los mosaicos a `tile.openstreetmap.org`, sin los subdominios a, b y c |
| `frontend/src/paginas/Demo.test.jsx` (4 pruebas) | El panel de demo manda el escenario, la ruta, la parada y la velocidad elegidos, también en el abordaje automático y en el pago desde la app, y muestra la causa de un rechazo |
| `frontend/src/componentes/AvisosDelViaje.test.jsx` | «Van a subir» marca los mensajes directos nuevos y limpia la marca al abrir la conversación |
| `frontend/src/paginas/Rutas.test.jsx` (4 pruebas de soporte) | Vuelve a buscar el viaje en curso cada 30 s. La cámara del mapa muestra la ruta entera al llegar y con «Toda la ruta», va a la parada tocada en la lista o en el mapa, y sigue al bus hasta que se arrastra el mapa; tocar el bus lo vuelve a seguir |
| `frontend/src/componentes/recorrido.test.js` (3 pruebas) | Mide distancias como el servidor y une con un tramo punteado la primera parada que queda lejos de lo grabado (REG-01 empieza en Parque Urbano, no en Makro Parque) |
| `tests/test_hu11_recarga.py` (5 pruebas de soporte) | Un reenvío de la recarga con el mismo `id_cliente` no la duplica; el administrador ve las recargas pendientes y rechaza una, que ya no se puede aprobar; un chofer no pide recargas y un ajuste sin motivo se rechaza; la recarga de un administrador solo la aprueba otro y nadie ajusta sus propios créditos (C-46) |
| `tests/test_hu13_retiro.py` (2 pruebas de soporte) | Un reenvío del retiro no retira dos veces y solo un chofer retira su saldo |
| `tests/test_hu16_modificar_ruta.py` (2 pruebas de soporte) | El administrador cambia la hora de llegada a la U de un horario y se aplica al momento; un chofer no aprueba un cambio de ruta y la causa nombra el cambio de ruta, no las paradas |
| `tests/test_hu01_registro.py` (2 pruebas de soporte, C-43) | Con el correo de ejemplo `<código>@upb.example` en el padrón, la persona se registra con su correo de la UPB y entra con él; no se aceptan correos de fuera de la UPB ni uno que ya usa otra cuenta, y si el padrón trae un correo de la UPB tiene que ser ese |
| `tests/test_recorrido_por_las_calles.py` (11 pruebas de soporte, C-44 y C-45) | Con un OSRM falso: las posiciones del registro se pegan a las calles, se quitan las idas y vueltas del GPS salvo que una parada esté en ellas, los tramos sueltos y las paradas de las puntas se unen por las calles, la precisión del GPS limita cuánto se mueve cada posición, más de 10 posiciones van en trozos y un error de OSRM se informa; `ajustar_recorrido` guarda el archivo de la Ruta Sur, `cargar_rutas` cambia el recorrido grabado por ese pero no uno cambiado en la app (C-45), y el primer registro de una ruta lo usa |
| `tests/test_sqlite_local.py::test_T21_dos_escrituras_a_la_vez_esperan_su_turno_en_sqlite` | Con la base SQLite de desarrollo y de la integración continua, una transacción que lee y después escribe (como `registrar_posicion` en la simulación del panel Demo) y otra que escribe en medio (como un inicio de sesión) terminan las dos: con transacciones `IMMEDIATE`, la segunda espera su turno en vez de fallar con «database is locked» |
| `frontend/src/paginas/Creditos.test.jsx` (2 pruebas de soporte) | El administrador aprueba una recarga pendiente desde la pantalla y sale de la lista; la recarga que pide él aparece en sus pendientes sin botones y su cuenta no está entre las que puede ajustar (C-46) |
| `tests/test_hu12_pago.py` (7 pruebas de soporte, C-47) | Un viaje Programado o Cancelado no se cobra («el viaje no está en curso ni terminado»); el estudiante vuelve a ver su comprobante con `mi-pago` y otra persona no lo ve; el chofer encuentra un comprobante por su ID `PAGO-…`, completo o en parte; marca el efectivo por código exacto a quien subió sin la app, sin movimiento de créditos, y no dos veces («ese estudiante ya pagó este viaje») ni con un código que no es de un estudiante; no marca efectivo en un viaje Programado; y el estudiante ve en «Viajes por pagar» solo los viajes terminados en que subió y no pagó |
| `frontend/src/componentes/PagosDelViaje.test.jsx` (3 pruebas de soporte, C-47) | El estudiante vuelve a ver su comprobante y no le aparece «Pagar» otra vez; con el viaje Terminado todavía puede pagar; el chofer marca el efectivo por código |
| `frontend/src/paginas/Creditos.test.jsx` (1 prueba de soporte, C-47) | El estudiante paga desde «Viajes por pagar» un viaje terminado y ve su comprobante y su saldo nuevo |
| `frontend/src/paginas/Viajes.test.jsx` (1 prueba de soporte, C-47) | Un viaje Programado del chofer todavía no muestra comprobantes |
| `frontend/src/componentes/CambiosDeRuta.test.jsx` (3 pruebas de soporte, T20) | El chofer propone un cambio de ruta y ve su estado, sin la hora de llegada; el administrador ve la hora de llegada y aprueba o rechaza; se muestra la causa exacta de un rechazo (HU-16) |
| `frontend/src/componentes/ConfirmadosDelViaje.test.jsx` (3 pruebas de soporte, T20) | Muestra cuántos confirmaron, la parada de cada uno y el aviso de mínimo; si el servidor no deja ver el viaje, muestra su causa; vuelve a consultar cada 15 s, porque los estudiantes confirman mientras el chofer mira (HU-17) |
| `frontend/src/paginas/Viajes.test.jsx` (2 pruebas de soporte, T20) | Mis viajes pide los confirmados con el id de cada viaje y los muestra; de un viaje Terminado no los pide (HU-17) |

### Pruebas de punta a punta (T21)

Corren la app real en Chromium, con varias cuentas a la vez: el servidor con sus WebSockets, una base nueva sembrada por `e2e/semilla.py` y la interfaz construida. No son criterios: comprueban que las historias ya hechas funcionan juntas, del navegador a la base, y que una a otra no se rompen (C-38). Se corren con `pytest e2e` ([guía de desarrollo](guia-desarrollo.md), sección 2) y en cada Pull Request.

| Prueba | Qué recorre | Historias |
|---|---|---|
| `e2e/test_cuentas.py::test_una_persona_del_padron_se_registra_y_entra` | Los ocho pasos de la [sesión 12, sección 7](sesion-12-arquitectura.md): Ismael se registra, sale, entra con su código y con su correo; se rechazan la contraseña incorrecta, a Lucía (inactiva) y un segundo registro | HU-01, HU-02 |
| `e2e/test_viaje.py::test_el_estudiante_ve_el_bus_en_vivo` | Marco inicia su viaje y comparte el GPS; Ana ve el bus en vivo y el viaje en curso | HU-05, HU-06 |
| `e2e/test_viaje.py::test_el_chofer_ve_en_vivo_quien_va_a_subir` | Ana avisa «Voy a subir» en Petrol y a Marco le llega la alerta sin recargar; Ana cancela y sale de su lista | HU-07 |
| `e2e/test_chats.py::test_el_chat_directo_llega_en_vivo_en_los_dos_sentidos` | Valeria, confirmada, le escribe a Marco; él lo ve con su nombre y contesta con «Ya llego», que le llega en vivo | HU-14 |
| `e2e/test_chats.py::test_el_chat_de_la_ruta_llega_a_sus_miembros` | Rosa elige la Ruta Norte y escribe; Ana la elige, ve el historial y su respuesta le llega a Rosa en vivo | HU-15 |
| `e2e/test_demo.py::test_el_panel_demo_mueve_un_bus_simulado` | Hugo corre «Recorrido» en la Ruta Sur, que carga su recorrido grabado (C-37); Ana ve el bus simulado y Hugo lo detiene | T23 |
| `e2e/test_creditos.py::test_la_recarga_aprobada_suma_y_el_chofer_retira_su_saldo` | Ana pide 20 Bs y ve la recarga Pendiente; Hugo le da 40 créditos a Marco con un motivo y aprueba la recarga de Ana, que ve sus 20 créditos; Marco retira todo y queda en 0 | HU-11, HU-13 |
| `e2e/test_pantallas.py::test_se_ve_bien_en_celular_y_computadora` (20 pruebas) | Diez pantallas en el celular y en la computadora, cada una con su rol (`/creditos` como administrador y como chofer): no se desplazan hacia el costado y no tienen errores de JavaScript; las capturas quedan en `e2e/capturas/` | Definition of Done |

## 3. Criterios por hacer

Ninguno. Desde el 11/12/2026 los 75 criterios de la [sesión 7](sesion-07-modelos.md) están en la sección 1 con su test en verde, y no se recortó ninguno. HU-16 y HU-17 todavía no tienen pantalla (T20, #15): sus criterios se prueban por la API.

## 4. Participación y asistencia utilizada

- **Hugo Zuñiga:** dejó la base con estos tests.
- **Andrés Laura Vargas:** implementó HU-08 (T15) con sus cuatro tests.
- **Andrés Laura Vargas:** implementó HU-09, HU-10 y HU07-CA6 (T16) con sus once tests.
- **Hugo Zuñiga (10/12/2026):** encontró por qué falló una vez la prueba de punta a punta del panel Demo («database is locked» de SQLite) y agregó la prueba de soporte de dos escrituras a la vez (T21), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (10/12/2026):** agregó la prueba de soporte de C-45, que el despliegue no pise un recorrido cambiado en la app, con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (11/12/2026):** agregó las pruebas de soporte de C-46 (la recarga de un administrador la revisa otro), con asistencia de Claude (Anthropic).
- **Andrés Laura Vargas (10/12/2026):** implementó HU-16 y HU-17 (T20) con sus 8 tests de criterios.
- **Hugo Zuñiga (11/12/2026):** revisó y unió T20, agregó sus filas a la sección 1 y dos pruebas de soporte (la hora de llegada que cambia el administrador y la causa al revisar un cambio de ruta), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (14/12/2026):** agregó las pruebas de soporte del escenario del pago del simulador (T23), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (14/12/2026):** completó HU-12 con lo que pidió la revisión del pago (C-47) y sus pruebas de soporte, con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (08/12/2026):** agregó la trazabilidad de HU-11 y HU-13 (C-42), sus pruebas de soporte y la de punta a punta de los créditos, con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (27/11/2026, mediodía):** agregó el tipo de cada criterio (C-41), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (27/11/2026):** agregó la trazabilidad de T16 y la prueba de soporte de la sugerencia al revisarla, y las pruebas de soporte de la cámara del mapa y de los tramos sin grabar, con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (26/11/2026):** agregó la trazabilidad de HU-08 al revisar T15, con asistencia de Claude (Anthropic).
- **Sebastian Cruz:** agregó la trazabilidad de HU-05 y HU-06 al implementar T11.
- **Sebastian Cruz:** agregó las pruebas de soporte del despliegue T22.
- **Andrés Laura Vargas (14/12/2026):** agregó las pruebas de soporte de la pantalla de T20 (HU-16 y HU-17), unida el 15/12 (PR #63): tres de cambios de ruta y dos de confirmados.
- **Hugo Zuñiga (15/12/2026):** agregó las pruebas de soporte del arreglo de Mis viajes y de la consulta cada 15 s de los confirmados (T20), y las filas de la pantalla de T20, con asistencia de Claude (Anthropic).
- **Sebastian Cruz (14/12/2026):** agregó las pruebas de soporte del mapa en Render (T22): el Referer que pide OpenStreetMap y la dirección de los mosaicos, con asistencia de Claude (Anthropic).
- **Sebastian Cruz:** agregó la trazabilidad, las pruebas de privacidad y las correcciones de revisión de los canales de HU-14 y HU-15 al implementar T19.
- **Hugo Zuñiga (26/11/2026):** agregó las pruebas de soporte del simulador (T23).
- **Hugo Zuñiga (26/11/2026):** agregó las pruebas de punta a punta (T21), con asistencia de Claude (Anthropic).
- **Hugo Zuñiga (25/11/2026):** agregó la trazabilidad de HU-07 al implementar T14, con asistencia de Claude (Anthropic).
- **Asistencia de IA:** se usó Claude (Anthropic) para escribir los tests de la base y esta tabla; Sebastian usó OpenAI Codex para implementar y documentar HU-05, HU-06, HU-14, HU-15 y T22 siguiendo la skill del repositorio.
