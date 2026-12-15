import { useCallback, useEffect, useRef, useState } from "react";

import { api } from "../api/cliente.js";
import Aviso from "../componentes/Aviso.jsx";
import Boton from "../componentes/Boton.jsx";
import Campo from "../componentes/Campo.jsx";
import { crearId } from "../registro/cola.js";
import { useSesion } from "../sesion/SesionContexto.jsx";

const TIPOS = { recarga: "Recarga", pago: "Pago del viaje", devolucion: "Devolución", retiro: "Retiro", ajuste: "Ajuste" };
const ESTADOS = { pendiente: "Pendiente", aprobada: "Aprobada", rechazada: "Rechazada" };
const ESTILO_DEL_ESTADO = {
  pendiente: "bg-[#fdf1dc] text-[#7a4a00]",
  aprobada: "bg-[#e7f6ea] text-[#1d5b2c]",
  rechazada: "bg-fondo text-suave",
};
const TARJETA = "rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5";
const SIN_CONEXION = "Sin conexión: vuelve a intentarlo y no se repetirá.";

function fecha(momento) {
  return new Date(momento).toLocaleString("es-BO", {
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "America/La_Paz",
  });
}

const comoNumero = (texto) => (String(texto).trim() === "" ? NaN : Number(texto));

/**
 * Envía con `id_cliente`: si se corta la red, el siguiente intento de la misma
 * operación reusa el id y el servidor no la repite (BUS-RC-03).
 */
function useEnvioUnico() {
  const pendiente = useRef(null);
  return useCallback(async (clave, enviar) => {
    if (pendiente.current?.clave !== clave) pendiente.current = { clave, id: crearId() };
    const { id } = pendiente.current;
    try {
      const respuesta = await enviar(id);
      pendiente.current = null;
      return respuesta;
    } catch (falla) {
      if (!falla.esDeRed) pendiente.current = null;
      throw falla;
    }
  }, []);
}

const mensajeDeFalla = (falla) => ({ tipo: "error", texto: falla.esDeRed ? SIN_CONEXION : falla.causa });

/** HU-11: el estudiante pide una recarga; queda Pendiente hasta que la aprueba un administrador. */
function Recargar({ recargas, alPedir, esAdministrador }) {
  const [monto, setMonto] = useState("20");
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const enviarUnaVez = useEnvioUnico();

  async function pedir(evento) {
    evento.preventDefault();
    const valor = comoNumero(monto);
    setEnviando(true);
    try {
      const { recarga } = await enviarUnaVez(`recarga:${valor}`, (id) => api.pedirRecarga({ id_cliente: id, monto: valor }));
      alPedir(recarga);
      const quien = esAdministrador ? "otro administrador" : "un administrador";
      setMensaje({ tipo: "exito", texto: `Pediste ${recarga.monto} Bs. Tu saldo sube cuando ${quien} la aprueba.` });
    } catch (falla) {
      setMensaje(mensajeDeFalla(falla));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={pedir} noValidate className={`${TARJETA} space-y-4`}>
      <h2 className="font-titulo text-lg font-bold text-upb">Recargar</h2>
      <Campo
        etiqueta="Monto en Bs"
        tipo="number"
        inputMode="numeric"
        value={monto}
        onChange={(e) => setMonto(e.target.value)}
        ayuda={
          esAdministrador
            ? "Mínimo 5 Bs, en múltiplos de 5. Tu recarga la aprueba otro administrador; en la app real se paga en la pasarela de pagos."
            : "Mínimo 5 Bs, en múltiplos de 5. La aprueba un administrador."
        }
      />
      {mensaje && <Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso>}
      <Boton type="submit" className="w-full" disabled={enviando}>Pedir recarga</Boton>
      {recargas.length > 0 && (
        <ul aria-label="Mis recargas" className="divide-y divide-black/5">
          {recargas.map((r) => (
            <li key={r.id} className="flex items-center justify-between gap-3 py-2 text-sm">
              <span>
                <span className="font-semibold">{r.monto} Bs</span>
                <span className="text-suave"> · {fecha(r.pedida_en)}</span>
              </span>
              <span className={`shrink-0 rounded-full px-2.5 py-0.5 text-xs font-semibold ${ESTILO_DEL_ESTADO[r.estado]}`}>
                {ESTADOS[r.estado]}
              </span>
            </li>
          ))}
        </ul>
      )}
    </form>
  );
}

/** HU-13: el chofer retira todo o parte de su saldo (simulado). */
function Retirar({ saldo, alRetirar }) {
  const [monto, setMonto] = useState("");
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const enviarUnaVez = useEnvioUnico();

  async function retirar(evento) {
    evento.preventDefault();
    const valor = comoNumero(monto);
    setEnviando(true);
    try {
      const respuesta = await enviarUnaVez(`retiro:${valor}`, (id) => api.retirar({ id_cliente: id, monto: valor }));
      alRetirar(respuesta);
      setMonto("");
      setMensaje({ tipo: "exito", texto: `Retiraste ${valor} Bs. Te quedan ${respuesta.saldo} Bs.` });
    } catch (falla) {
      setMensaje(mensajeDeFalla(falla));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={retirar} noValidate className={`${TARJETA} space-y-4`}>
      <h2 className="font-titulo text-lg font-bold text-upb">Retirar</h2>
      <Campo
        etiqueta="Monto a retirar (Bs)"
        tipo="number"
        inputMode="numeric"
        value={monto}
        onChange={(e) => setMonto(e.target.value)}
        ayuda="El retiro es simulado: queda registrado y tu saldo baja."
      />
      {mensaje && <Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso>}
      <div className="flex gap-2">
        <Boton type="submit" className="flex-1" disabled={enviando}>Retirar</Boton>
        <Boton variante="secundario" onClick={() => setMonto(String(saldo))} disabled={saldo <= 0}>
          Todo
        </Boton>
      </div>
    </form>
  );
}

function Movimientos({ movimientos }) {
  return (
    <section className={TARJETA}>
      <h2 className="font-titulo text-lg font-bold text-upb">Movimientos</h2>
      {movimientos.length === 0 ? (
        <p className="mt-2 text-sm text-suave">Todavía no hay movimientos.</p>
      ) : (
        <ul aria-label="Movimientos" className="mt-3 divide-y divide-black/5">
          {movimientos.map((m) => (
            <li key={m.id} className="flex items-start justify-between gap-3 py-2 text-sm">
              <span className="min-w-0">
                <span className="block font-semibold">
                  {TIPOS[m.tipo] ?? m.tipo}
                  {m.motivo ? `: ${m.motivo}` : ""}
                </span>
                <span className="block text-suave">
                  {fecha(m.creado_en)}
                  {m.tipo === "ajuste" && m.hecho_por ? ` · por ${m.hecho_por.nombre}` : ""}
                </span>
              </span>
              <span className={`shrink-0 font-semibold ${m.monto > 0 ? "text-[#1d5b2c]" : "text-[#b42318]"}`}>
                {m.monto > 0 ? "+" : "−"}
                {Math.abs(m.monto)}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

/** HU-12 (C-47): se paga al final; aquí quedan los viajes terminados en que subió y todavía no pagó. */
function ViajesPorPagar({ viajes, alPagar }) {
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(null);
  const enviarUnaVez = useEnvioUnico();

  async function pagar(viaje) {
    setEnviando(viaje.id);
    try {
      const { pago } = await enviarUnaVez(`pago:${viaje.id}`, (id) => api.pagarViaje(viaje.id, { id_cliente: id }));
      setMensaje({ tipo: "exito", texto: `Pagaste el viaje de la ${viaje.ruta.nombre}: comprobante ${pago.comprobante}.` });
      alPagar();
    } catch (falla) {
      setMensaje(mensajeDeFalla(falla));
    } finally {
      setEnviando(null);
    }
  }

  if (!viajes.length && !mensaje) return null;
  return (
    <section className={TARJETA}>
      <h2 className="font-titulo text-lg font-bold text-upb">Viajes por pagar</h2>
      {mensaje && <div className="mt-2"><Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso></div>}
      {viajes.length > 0 && (
        <ul aria-label="Viajes por pagar" className="mt-3 divide-y divide-black/5">
          {viajes.map((viaje) => (
            <li key={viaje.id} className="flex flex-wrap items-center justify-between gap-3 py-2 text-sm">
              <span className="min-w-0">
                <span className="block font-semibold">{viaje.ruta.nombre}</span>
                <span className="block text-suave">
                  {viaje.fecha.split("-").reverse().join("/")} · {viaje.horario.salida} · {viaje.horario.sentido}
                </span>
              </span>
              <Boton variante="secundario" disabled={enviando === viaje.id} onClick={() => pagar(viaje)}>
                Pagar 5 créditos
              </Boton>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

/** HU-11 (C-29): el administrador aprueba o rechaza recargas y da o quita créditos con un motivo. */
function PanelDelAdministrador({ yo, recargasPedidas }) {
  const [pendientes, setPendientes] = useState([]);
  const [cuentas, setCuentas] = useState([]);
  const [mensaje, setMensaje] = useState(null);
  const [ajuste, setAjuste] = useState({ cuenta: "", monto: "", motivo: "" });
  const [mensajeAjuste, setMensajeAjuste] = useState(null);
  const enviarUnaVez = useEnvioUnico();

  // Se vuelve a pedir cuando el mismo administrador pide una recarga, para que aparezca en la lista.
  useEffect(() => {
    api.recargasPendientes().then(({ recargas }) => setPendientes(recargas)).catch((f) => setMensaje(mensajeDeFalla(f)));
  }, [recargasPedidas]);

  // C-46: sus propios créditos los ajusta otro administrador.
  useEffect(() => {
    api
      .usuarios()
      .then(({ usuarios }) => setCuentas(usuarios.filter((u) => u.activa && u.id !== yo.id)))
      .catch((f) => setMensajeAjuste(mensajeDeFalla(f)));
  }, [yo.id]);

  async function revisar(recarga, aprobar) {
    try {
      await (aprobar ? api.aprobarRecarga(recarga.id) : api.rechazarRecarga(recarga.id));
      setPendientes((lista) => lista.filter((r) => r.id !== recarga.id));
      setMensaje({
        tipo: "exito",
        texto: aprobar
          ? `Recarga de ${recarga.estudiante.nombre} aprobada: ${recarga.monto} créditos.`
          : `Recarga de ${recarga.estudiante.nombre} rechazada.`,
      });
    } catch (falla) {
      setMensaje(mensajeDeFalla(falla));
    }
  }

  const cambiar = (campo) => (e) => setAjuste((a) => ({ ...a, [campo]: e.target.value }));

  async function ajustar(signo) {
    const cuenta = Number(ajuste.cuenta);
    const monto = signo * comoNumero(ajuste.monto);
    const nombre = cuentas.find((c) => c.id === cuenta)?.nombre ?? "La cuenta";
    try {
      const { saldo } = await enviarUnaVez(`ajuste:${cuenta}:${monto}:${ajuste.motivo}`, (id) =>
        api.ajustarCreditos({ id_cliente: id, cuenta, monto, motivo: ajuste.motivo }),
      );
      setMensajeAjuste({ tipo: "exito", texto: `${nombre} queda con ${saldo} créditos.` });
      setAjuste((a) => ({ ...a, monto: "", motivo: "" }));
    } catch (falla) {
      setMensajeAjuste(mensajeDeFalla(falla));
    }
  }

  return (
    <div className="space-y-6">
      <section className={TARJETA}>
        <h2 className="font-titulo text-lg font-bold text-upb">Recargas pendientes</h2>
        {mensaje && <div className="mt-3"><Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso></div>}
        {pendientes.length === 0 ? (
          <p className="mt-2 text-sm text-suave">No hay recargas por aprobar.</p>
        ) : (
          <ul aria-label="Recargas pendientes" className="mt-3 divide-y divide-black/5">
            {pendientes.map((r) => (
              <li key={r.id} className="flex flex-wrap items-center justify-between gap-2 py-2 text-sm">
                <span>
                  <span className="font-semibold">{r.estudiante.nombre}</span>
                  {r.estudiante.codigo && <span className="text-suave"> · {r.estudiante.codigo}</span>}
                  <span className="block text-suave">{r.monto} Bs · {fecha(r.pedida_en)}</span>
                </span>
                {r.estudiante.id === yo.id ? (
                  <span className="text-xs font-semibold text-suave">Es tuya: la revisa otro administrador</span>
                ) : (
                  <span className="flex gap-2">
                    <Boton onClick={() => revisar(r, true)} aria-label={`Aprobar la recarga de ${r.estudiante.nombre}`}>
                      Aprobar
                    </Boton>
                    <Boton variante="secundario" onClick={() => revisar(r, false)} aria-label={`Rechazar la recarga de ${r.estudiante.nombre}`}>
                      Rechazar
                    </Boton>
                  </span>
                )}
              </li>
            ))}
          </ul>
        )}
      </section>
      <form onSubmit={(e) => e.preventDefault()} noValidate className={`${TARJETA} space-y-4`}>
        <h2 className="font-titulo text-lg font-bold text-upb">Dar o quitar créditos</h2>
        <label className="block">
          <span className="mb-1 block text-sm font-semibold">Cuenta</span>
          <select
            value={ajuste.cuenta}
            onChange={cambiar("cuenta")}
            className="w-full rounded-lg border border-[#c9cfdc] bg-campo px-3 py-2.5"
          >
            <option value="">Elige una cuenta</option>
            {cuentas.map((c) => (
              <option key={c.id} value={c.id}>
                {c.nombre}
                {c.codigo ? ` · ${c.codigo}` : ""}
              </option>
            ))}
          </select>
        </label>
        <Campo etiqueta="Créditos" tipo="number" inputMode="numeric" value={ajuste.monto} onChange={cambiar("monto")} />
        <Campo
          etiqueta="Motivo"
          value={ajuste.motivo}
          onChange={cambiar("motivo")}
          ayuda="Queda en el movimiento, con tu nombre: por ejemplo «demo» o «recarga de más»."
        />
        {mensajeAjuste && <Aviso tipo={mensajeAjuste.tipo}>{mensajeAjuste.texto}</Aviso>}
        <div className="flex gap-2">
          <Boton className="flex-1" onClick={() => ajustar(1)} disabled={!ajuste.cuenta}>Dar</Boton>
          <Boton variante="secundario" className="flex-1" onClick={() => ajustar(-1)} disabled={!ajuste.cuenta}>
            Quitar
          </Boton>
        </div>
      </form>
    </div>
  );
}

/** HU-11 a HU-13: saldo y movimientos; el estudiante recarga y paga lo que debe, el chofer retira y el administrador revisa. */
export default function Creditos() {
  const { usuario } = useSesion();
  const [resumen, setResumen] = useState(null);
  const [error, setError] = useState("");
  const [recargasPedidas, setRecargasPedidas] = useState(0);
  const esChofer = usuario.rol === "chofer";
  const esAdministrador = usuario.rol === "administrador";
  const puedeRecargar = Boolean(usuario.puede_actuar_como_estudiante);

  const cargar = useCallback(() => {
    api
      .creditos()
      .then((datos) => {
        setResumen(datos);
        setError("");
      })
      .catch((falla) => setError(mensajeDeFalla(falla).texto));
  }, []);

  useEffect(() => {
    cargar();
  }, [cargar]);

  const agregarRecarga = (recarga) => {
    setResumen((r) => ({ ...r, recargas: [recarga, ...r.recargas.filter((x) => x.id !== recarga.id)] }));
    setRecargasPedidas((n) => n + 1);
  };
  const aplicarRetiro = ({ movimiento, saldo }) =>
    setResumen((r) => ({ ...r, saldo, movimientos: [movimiento, ...r.movimientos.filter((m) => m.id !== movimiento.id)] }));

  return (
    <main className={`mx-auto grid gap-6 px-4 py-8 ${esAdministrador ? "max-w-5xl lg:grid-cols-2" : "max-w-xl"}`}>
      <div className="space-y-6">
        <section className={TARJETA}>
          <h1 className="text-sm font-semibold text-suave">{esChofer ? "Mi saldo" : "Mis créditos"}</h1>
          {error && <div className="mt-2"><Aviso tipo="error">{error}</Aviso></div>}
          {resumen && (
            <>
              <output aria-label="Saldo" className="mt-1 block font-titulo text-4xl font-extrabold text-upb">
                {resumen.saldo} <span className="text-lg font-bold">{esChofer ? "Bs" : "créditos"}</span>
              </output>
              <p className="mt-1 text-sm text-suave">
                {esChofer ? "Lo que pagaron con créditos en tus viajes. 1 crédito = 1 Bs." : "1 crédito = 1 Bs. Un viaje cuesta 5."}
              </p>
            </>
          )}
        </section>
        {resumen && puedeRecargar && <ViajesPorPagar viajes={resumen.por_pagar ?? []} alPagar={cargar} />}
        {resumen && puedeRecargar && <Recargar recargas={resumen.recargas} alPedir={agregarRecarga} esAdministrador={esAdministrador} />}
        {resumen && esChofer && <Retirar saldo={resumen.saldo} alRetirar={aplicarRetiro} />}
        {resumen && <Movimientos movimientos={resumen.movimientos} />}
      </div>
      {esAdministrador && <PanelDelAdministrador yo={usuario} recargasPedidas={recargasPedidas} />}
    </main>
  );
}
