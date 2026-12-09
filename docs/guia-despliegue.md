# Guía de despliegue en Render

- Proyecto: UPBus — Buses UPB en tiempo real (UPB Santa Cruz)
- Responsable: Sebastian Cruz
- Fecha: 25/11/2026 · Actualizado: 09/12/2026 (de dónde sale el padrón de la clase, sección 3.1) · Tarea T22 · Issue [#17](https://github.com/hugozuniga770/UPBus/issues/17)
- Estado: configuración en `develop` (PR #26); falta publicar en Render

## 1. Decisión

UPBus se publica como un **Web Service gratuito de Render** construido con Docker y una base **Render Postgres gratuita**. El servicio web expone HTTPS, HTTP y WebSocket por el mismo dominio. Corre una sola instancia y un solo proceso Daphne, por eso la capa en memoria de Django Channels es suficiente para el MVP.

La interfaz React se compila dentro de la imagen. Django entrega su `index.html`, WhiteNoise entrega los recursos de `/static/` y Daphne sirve HTTP y WebSocket. El contenedor ejecuta las migraciones y `cargar_rutas` antes de arrancar.

Fuentes oficiales: [Web Services](https://render.com/docs/web-services), [WebSockets](https://render.com/docs/websocket), [desplegar Django](https://render.com/docs/deploy-django) y [Blueprints](https://render.com/docs/blueprint-spec).

## 2. Límites del plan gratuito

- El servicio se suspende después de 15 minutos sin tráfico y la primera visita puede tardar mientras vuelve a arrancar. Las solicitudes HTTP y los mensajes entrantes de conexiones WebSocket cuentan como tráfico.
- El disco del contenedor es efímero. Por eso los usuarios, viajes y mensajes van en PostgreSQL, no en el archivo SQLite del contenedor.
- La base PostgreSQL gratuita vence a los 30 días. Para la demostración se debe crear o renovar cerca de la fecha de uso y conservar un respaldo si hace falta.
- El padrón real nunca se incluye en la imagen ni en Git. Se carga con la opción **Secret File** de Render.

Los detalles vigentes del plan están en [Free Deploys](https://render.com/docs/free) y la carga segura del padrón en [Environment Variables and Secrets](https://render.com/docs/configure-environment-variables).

## 3. Publicar desde `develop`

1. Integra el Pull Request de T22 en `develop`. No publiques desde `main` ni subas cambios directos a `develop`.
2. En Render, elige **New > Blueprint** y conecta `hugozuniga770/UPBus`.
3. Selecciona la rama `develop`. Render leerá `render.yaml` y propondrá `upbus-santa-cruz` y `upbus-db`, ambos con plan gratuito.
4. Antes de desplegar, revisa que `UPBUS_DEBUG` sea `0`, que `UPBUS_SECRET_KEY` tenga un valor generado y que `DATABASE_URL` venga de `upbus-db`.
5. En el servicio web, abre **Environment > Secret Files** y crea un archivo llamado `padron.local.json`; Render lo expondrá como `/etc/secrets/padron.local.json`. Pega como contenido el archivo generado con `importar_padron` (sección 3.1); no lo copies a una variable visible ni al repositorio.
6. Confirma que `UPBUS_PADRON` valga `/etc/secrets/padron.local.json` y ejecuta el despliegue.

### 3.1 El padrón de la clase (`padron.local.json`)

- Es la lista real de la clase: 28 personas (25 estudiantes y los 3 integrantes como administradores), con su código, nombre y correo. Hugo la armó el 18/11/2026 con `importar_padron` desde la lista de la clase de OneDrive (C-20).
- **No está en GitHub ni hay que subirla:** el repositorio es público y `.gitignore` la deja afuera. Por eso no aparece al clonar.
- Quien publica la consigue de una de dos formas: se la pide a Hugo, que la pasa **por privado** (WhatsApp o Drive), o la genera con la lista de OneDrive y `importar_padron`, como dice [`padron/LEEME.md`](../padron/LEEME.md).
- En Render va **solo** como Secret File (paso 5). Nunca en un issue, un Pull Request, un commit ni una variable de entorno visible.
- Sin ese archivo, en Render el registro falla, porque `UPBUS_PADRON` apunta a `/etc/secrets/padron.local.json`. Para probar el despliegue sin datos reales, se puede pegar en ese Secret File el contenido de `padron/padron.json` (el de ejemplo) y cambiarlo después por el de la clase.

El comando de arranque hace, en orden:

```text
python manage.py migrate
python manage.py cargar_rutas
daphne -b 0.0.0.0 -p $PORT config.asgi:application
```

## 4. Cargar las paradas de la Ruta Sur

La base nueva empieza con las rutas y los horarios, pero no con las paradas de REG-01.

**Lo más simple:** entra a la app publicada con una cuenta de administrador, abre **Demo** e inicia una simulación de la Ruta Sur. Como la ruta todavía no tiene recorrido, el panel carga el respaldo de REG-01 que viene en la imagen, a nombre de esa cuenta (C-37).

**Sin pasar por la demo:** el plan gratuito no ofrece Shell ni trabajos sueltos, así que, después del primer despliegue:

1. Registra en la app publicada una cuenta que tenga rol `administrador` en el padrón secreto.
2. En Render, abre `upbus-db`, copia **External Database URL** y no la compartas ni la guardes en Git.
3. Desde una computadora con este repositorio, conecta temporalmente `manage.py` a esa URL e importa el respaldo con el código de la cuenta anterior.

En PowerShell:

```powershell
$env:DATABASE_URL = "<External Database URL de upbus-db>"
python manage.py importar_registro rutas/datos/registros/registro-sur-0640-2026-11-25.json --usuario <código de esa cuenta>
Remove-Item Env:DATABASE_URL
```

En Bash:

```bash
DATABASE_URL="<External Database URL de upbus-db>" python manage.py importar_registro rutas/datos/registros/registro-sur-0640-2026-11-25.json --usuario <código de esa cuenta>
```

El comando es idempotente: si ese respaldo ya se importó, lo rechaza en vez de duplicar las paradas. Cuando termine, la Ruta Sur debe mostrar el recorrido y sus paradas en la app y en el simulador.

## 5. Comprobación

Cuando Render indique **Live**:

1. Abre la URL `https://upbus-santa-cruz.onrender.com` que muestre Render. Debe redirigir siempre a HTTPS y cargar la interfaz.
2. Registra una cuenta que exista en el archivo secreto. Un código del padrón de ejemplo no tiene por qué funcionar en este entorno.
3. Inicia sesión y abre una ruta. Confirma en las herramientas del navegador que `/api/...` responde por HTTPS.
4. Con dos navegadores o celulares, inicia un viaje y comprueba que la ubicación llegue por `wss://.../ws/viajes/<id>/`.
5. Reinicia o vuelve a desplegar el servicio y comprueba que la cuenta siga en la base PostgreSQL.

Si la primera visita devuelve temporalmente 502, espera a que el evento de despliegue indique **Live** y revisa sus logs. Un error permanente antes de Daphne suele indicar una migración, una variable o el archivo secreto faltante.

## 6. Actualizar

Los cambios futuros entran a `develop` por Pull Request. Al actualizar esa rama, Render reconstruye el contenedor y ejecuta las migraciones. El padrón permanece como secreto del servicio y la base permanece separada del contenedor.

Antes de la demostración, revisa la fecha de vencimiento de PostgreSQL y ejecuta las comprobaciones de la sección 5.

## 7. Participación y asistencia utilizada

- **Sebastian Cruz:** responsable de T22, de la elección del hosting y de la publicación.
- **Asistencia de IA:** Sebastian usó OpenAI Codex para consultar la documentación oficial de Render, preparar la configuración, las pruebas y esta guía.
