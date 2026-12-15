# Guía de despliegue en Render

- Proyecto: UPBus — Buses UPB en tiempo real (UPB Santa Cruz)
- Responsable: Sebastian Cruz
- Fecha: 25/11/2026 · Tarea T22 · Issue [#17](https://github.com/hugozuniga770/UPBus/issues/17)
- Estado al 09/12/2026: Blueprint creado desde `develop`, PostgreSQL disponible, padrón privado cargado como Secret File y servicio web **Live**. El registro con un código ficticio devuelve el rechazo esperado del padrón. Pendiente: comprobar registro válido, sesión, WebSocket y persistencia con una cuenta autorizada.
- 10/12/2026: el despliegue es automático con el Deploy Hook cuando un cambio entra a `develop` y pasan las pruebas (sección 6).
- URL pública: https://upbus-santa-cruz.onrender.com
- Blueprint: https://dashboard.render.com/blueprint/exs-dccko8s9v7es73d50520/resources

## 1. Decisión

UPBus se publica como un **Web Service gratuito de Render** construido con Docker y una base **Render Postgres gratuita**. El servicio web expone HTTPS, HTTP y WebSocket por el mismo dominio. Corre una sola instancia y un solo proceso Daphne, por eso la capa en memoria de Django Channels es suficiente para el MVP.

La interfaz React se compila dentro de la imagen. Django entrega su `index.html`, WhiteNoise entrega los recursos de `/static/` y Daphne sirve HTTP y WebSocket. El contenedor ejecuta las migraciones y `cargar_rutas` antes de arrancar.

Fuentes oficiales: [Web Services](https://render.com/docs/web-services), [WebSockets](https://render.com/docs/websocket), [desplegar Django](https://render.com/docs/deploy-django) y [Blueprints](https://render.com/docs/blueprint-spec).

## 2. Límites del plan gratuito

- El servicio se suspende después de 15 minutos sin tráfico y la primera visita puede tardar mientras vuelve a arrancar. Las solicitudes HTTP y los mensajes entrantes de conexiones WebSocket cuentan como tráfico.
- El disco del contenedor es efímero. Por eso los usuarios, viajes y mensajes van en PostgreSQL, no en el archivo SQLite del contenedor.
- La base PostgreSQL gratuita vence a los 30 días. Para la demostración se debe crear o renovar cerca de la fecha de uso y conservar un respaldo si hace falta.
- La base creada el 09/12/2026 indica vencimiento el **08/01/2027** en Render. El plan gratuito no incluye copias de seguridad administradas.
- El padrón real nunca se incluye en la imagen ni en Git. Se carga con la opción **Secret File** de Render.

Los detalles vigentes del plan están en [Free Deploys](https://render.com/docs/free) y la carga segura del padrón en [Environment Variables and Secrets](https://render.com/docs/configure-environment-variables).

## 3. Publicar desde `develop`

1. Integra el Pull Request de T22 en `develop`. No publiques desde `main` ni subas cambios directos a `develop`.
2. En Render, elige **Blueprints > New Blueprint Instance**. Se puede usar la URL pública `https://github.com/hugozuniga770/UPBus` sin conceder acceso a la cuenta de GitHub.
3. Selecciona la rama `develop`. Render leerá `render.yaml` y propondrá `upbus-santa-cruz` y `upbus-db`, ambos con plan gratuito.
4. Revisa que `UPBUS_DEBUG` sea `0`, que `UPBUS_SECRET_KEY` tenga un valor generado y que `DATABASE_URL` venga de `upbus-db`. El Blueprint del 09/12/2026 creó ambos recursos en plan Free y el primer despliegue pasó las migraciones y la comprobación de salud.
5. En el servicio web, abre **Environment > Secret Files** y crea un archivo llamado `padron.local.json`; Render lo expondrá como `/etc/secrets/padron.local.json`. Pega como contenido el archivo generado con `importar_padron`; no lo copies a una variable visible ni al repositorio.
6. Confirma que `UPBUS_PADRON` valga `/etc/secrets/padron.local.json` y vuelve a desplegar después de crear el Secret File. **La app publicada no acepta registros de la clase hasta cargar ese archivo.**

### 3.1 El padrón de la clase (`padron.local.json`)

Agregado el 09/12/2026, cuando Sebastian preguntó de dónde sacarlo para el paso 5.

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

Cuando Render indique **Live** y el padrón secreto esté cargado:

1. Abre la URL `https://upbus-santa-cruz.onrender.com` que muestre Render. Debe redirigir siempre a HTTPS y cargar la interfaz. El 09/12/2026 se comprobó que la interfaz y `/api/sesion` responden por HTTPS, que las migraciones terminaron y que el servicio está Live. Render mostró `padron.local.json` en **Secret Files** y el despliegue posterior terminó correctamente. El formulario de registro rechazó el código ficticio `99999999` con «código no encontrado en el padrón», sin responder 502.
2. Registra una cuenta que exista en el archivo secreto. Un código del padrón de ejemplo no tiene por qué funcionar en este entorno.
3. Inicia sesión y abre una ruta. Confirma en las herramientas del navegador que `/api/...` responde por HTTPS.
4. Con dos navegadores o celulares, inicia un viaje y comprueba que la ubicación llegue por `wss://.../ws/viajes/<id>/`.
5. Reinicia o vuelve a desplegar el servicio y comprueba que la cuenta siga en la base PostgreSQL.

Si la primera visita devuelve temporalmente 502, espera a que el evento de despliegue indique **Live** y revisa sus logs. Un error permanente antes de Daphne suele indicar una migración, una variable o el archivo secreto faltante.

Si el mapa sale con mosaicos «Access blocked» de OpenStreetMap, el pedido llegó sin Referer. Pasó en Render hasta el 14/12/2026: Django respondía con `Referrer-Policy: same-origin`, su valor por omisión, y el navegador no le decía a `tile.openstreetmap.org` desde qué sitio se pedía el mapa, algo que su [política de uso](https://operations.osmfoundation.org/policies/tiles/) exige ([mosaicos bloqueados](https://wiki.openstreetmap.org/wiki/Blocked)). Desde entonces `SECURE_REFERRER_POLICY` vale `strict-origin-when-cross-origin`, que manda solo el origen de la app y no la página, y los mosaicos se piden a `tile.openstreetmap.org`, sin los subdominios a, b y c. Si vuelve a pasar en un solo navegador, prueba en una ventana de incógnito: alguna extensión de privacidad quita el Referer.

## 6. Actualizar

Los cambios futuros entran a `develop` por Pull Request. Este Blueprint se creó con la URL pública del repositorio, sin conectar GitHub a Render, y Render no ofrece Auto-Deploy de la rama con esta conexión. El padrón permanece como secreto del servicio y la base permanece separada del contenedor.

Desde el 10/12/2026 el despliegue es automático con el **Deploy Hook** del servicio ([documentación](https://render.com/docs/deploy-hooks)): cuando un cambio entra a `develop` y pasan las tres pruebas de la integración continua, el trabajo «Desplegar en Render» de `.github/workflows/pruebas.yml` llama al hook y Render despliega el último commit de `develop`, igual que con **Manual Deploy**.

- La URL del hook está en Render, en el servicio web: **Settings › Deploy › Deploy Hook**. Es secreta: va solo en el secreto `RENDER_DEPLOY_HOOK` del repositorio (**Settings › Secrets and variables › Actions**), nunca en un issue, un Pull Request, un commit ni el grupo.
- Si falta el secreto, el trabajo avisa y termina sin fallar: hay que desplegar con **Manual Deploy**.
- Si la URL se filtra, en Render se toca **Regenerate hook** y se guarda la nueva en el secreto.
- Un cambio en `render.yaml` (variables, plan, recursos) sigue necesitando **Manual sync** en el Blueprint: el hook solo vuelve a desplegar el código.

Antes de la demostración, revisa la fecha de vencimiento de PostgreSQL y ejecuta las comprobaciones de la sección 5.

## 7. Participación y asistencia utilizada

- **Sebastian Cruz:** responsable de T22, de la elección del hosting y de la publicación.
- **Asistencia de IA:** Sebastian usó OpenAI Codex para consultar la documentación oficial de Render, preparar la configuración, las pruebas, esta guía y crear y verificar el Blueprint del 09/12/2026.
- **Hugo Zuñiga (10/12/2026):** agregó el despliegue automático con el Deploy Hook (sección 6), con asistencia de Claude (Anthropic), que escribió el trabajo de la integración continua, su prueba de soporte y esta sección.
- **Sebastian Cruz (14/12/2026):** encontró en la comprobación final que el mapa salía «Access blocked» en Render. Se usó Claude (Anthropic) para encontrar la causa, escribir el arreglo con sus pruebas y la nota de la sección 5.
