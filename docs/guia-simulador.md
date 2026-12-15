# Guía del simulador: mostrar UPBus sin esperar a un bus real

- Proyecto: UPBus — Buses UPB en tiempo real (UPB Santa Cruz)
- Fecha: 26/11/2026 · Actualizado: 14/12/2026 (escenario «Pago desde la app» de T17). El 10/12/2026: escenarios «He subido» y «Abordaje automático» de T16. El 27/11/2026: seguir al bus en el mapa y T16 · Tarea T23: [#8](https://github.com/hugozuniga770/UPBus/issues/8)
- Para quién: los integrantes, para la demo en clase (T24) y para probar las historias con un viaje entero.

## 0. Qué hace

Mueve un bus por el recorrido **grabado** de una ruta (la Ruta Sur, de [REG-01](viajes-grabados.md)) y llama a los **mismos servicios que la app**: inicia el viaje, manda las posiciones del bus, avisa «Voy a subir» y comparte la ubicación del estudiante. Un escenario solo funciona si las reglas funcionan.

- El viaje queda marcado como **simulado**: en el mapa se ve «🧪 Bus simulado» en lugar de «🚌 Bus en vivo».
- Los viajes simulados **no enseñan horas**: pasar por las paradas no cambia la hora aproximada, que sale solo de viajes reales (C-28).
- El bus va a unos 25 km/h, manda una posición cada 25 m y se detiene 30 s en cada parada.
- Si el recorrido grabado empieza después de la primera parada, el bus va en línea recta hasta él, y el mapa dibuja ese tramo punteado. En la Ruta Sur ya no pasa: desde el recorrido por las calles (C-44) empieza en Makro Parque.
- Si en tu base la ruta todavía no tiene recorrido, pero hay uno grabado en `rutas/datos/registros/` (la Ruta Sur tiene REG-01), el panel Demo lo carga la primera vez, a nombre de quien inicia la simulación, y lo anota en la lista (C-37). Desde la terminal hay que cargarlo antes con `importar_registro`.
- Usa cuentas de demo que se crean solas y no pueden iniciar sesión: «Chofer de la simulación» y «Estudiante de la simulación»; en el escenario del pago, también «Administrador de la simulación», que aprueba la recarga del estudiante.

## 1. Escenarios

| Escenario | Qué pasa | Historia |
|---|---|---|
| `recorrido` | El bus recorre la ruta de punta a punta | HU-05, HU-06 |
| `no_se_presenta` | Un estudiante avisa «Voy a subir» en la segunda parada (u otra que elijas), comparte su ubicación y no sube. Cuando el bus llega a la parada siguiente, queda «no se presentó» | HU-07 |
| `he_subido` | Un estudiante avisa «Voy a subir» en la segunda parada (u otra que elijas) y comparte su ubicación. Cuando llega el bus, toca «He subido»: queda a bordo, deja de compartir su ubicación y al chofer le aparece «ha subido» | HU-10 (CA1) |
| `abordaje_automatico` | Como el anterior, pero sube sin tocar nada: su ubicación va con el bus y, cuando el bus se aleja más de 100 m de la parada, la app lo marca a bordo | HU-10 (CA5) |
| `pago` | Como el abordaje automático y, ya a bordo, el estudiante paga el viaje desde la app con 5 créditos y recibe su comprobante. Al terminar, el chofer ve el comprobante en los del viaje. Si al estudiante no le alcanza el saldo, antes pide una recarga de 5 créditos y la aprueba el «Administrador de la simulación» | HU-11, HU-12 |

En los escenarios en que el estudiante sube, su parada tiene que ser antes de la última, para que siga en el bus.

## 2. Desde el panel Demo (para la clase)

1. Entra con una cuenta de administrador y toca **Demo** en el inicio.
2. Elige el escenario, la ruta y la velocidad (10 significa diez veces más rápido: el viaje de 44 minutos dura unos 4). En los escenarios con estudiante («No se presenta», «He subido», «Abordaje automático» y «Pago desde la app») puedes elegir su parada.
3. Toca **Iniciar simulación** y abre **Rutas › Sur** en otra pestaña o en el celular: la ruta se ve entera y el bus se mueve en vivo. Toca **🚌 Seguir al bus**, o el bus mismo, para que la cámara lo siga; toca una parada, en el mapa o en la lista, para centrarla, y **🗺️ Toda la ruta** para volver a verla entera. Si arrastras el mapa, deja de seguir al bus y se queda donde lo dejaste.
4. El panel muestra lo que va pasando, incluido lo que le llega al chofer, como «Estudiante de la simulación va a subir en Parque Urbano». En el del pago se ve el comprobante, por ejemplo «Estudiante de la simulación pagó 5 créditos desde la app: comprobante PAGO-…», y al final cuántos comprobantes ve el chofer. **Detener** termina el viaje simulado. Corre una simulación a la vez.

La simulación corre dentro del servidor. Por eso, si el servidor se reinicia, la lista del panel empieza vacía; el viaje que haya quedado en curso se termina solo al iniciar la siguiente simulación.

## 3. Desde la terminal

```
python manage.py simular --lista
python manage.py simular recorrido --ruta sur --velocidad 10
python manage.py simular no_se_presenta --ruta sur --parada "Banco Ganadero"
python manage.py simular he_subido --ruta sur
python manage.py simular abordaje_automatico --ruta sur --sin-esperar
python manage.py simular pago --ruta sur --parada "Parque Urbano"
python manage.py simular recorrido --ruta sur --sin-esperar
```

- `--horario 11:00` elige otro horario; por defecto, el primer ingreso.
- `--sin-esperar` corre todo de una vez, para probar.

Desde la terminal, las pantallas abiertas ven el bus cada vez que vuelven a consultar el viaje, cada 30 s. Para verlo moverse en vivo hay que usar el panel. El motivo: la capa de WebSocket del MVP vive en la memoria del servidor (decisión de diseño, sesión 13–14) y la terminal es otro proceso.

## 4. Participación y asistencia utilizada

- **Hugo Zuñiga:** T23, el simulador y el panel de demo.
- **Asistencia de IA:** se usó Claude (Anthropic) para escribir el simulador, sus pruebas y esta guía.
- **Hugo Zuñiga (10/12/2026):** sumó los escenarios «He subido» y «Abordaje automático» de T16, con asistencia de Claude (Anthropic), que escribió primero sus pruebas de soporte y después el código y esta sección.
- **Hugo Zuñiga (14/12/2026):** sumó el escenario «Pago desde la app» de T17 (HU-11 y HU-12), con asistencia de Claude (Anthropic), que escribió primero sus pruebas de soporte y después el código y esta sección.
