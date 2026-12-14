import { useEffect, useState } from "react";

import { api } from "../api/cliente.js";
import Aviso from "./Aviso.jsx";
import Boton from "./Boton.jsx";

function idDePago() {
  return globalThis.crypto?.randomUUID?.() ?? `pago-${Date.now()}-${Math.random()}`;
}

// Se paga durante el viaje o al final, con el viaje ya terminado (C-47).
const SE_PAGA = ["en_curso", "terminado"];

/** HU-12: pagar durante el viaje o al final, y revisar los comprobantes al terminar. */
export default function PagosDelViaje({ viaje, esChofer, puedePagar }) {
  const [pagos, setPagos] = useState([]);
  const [pendientes, setPendientes] = useState([]);
  const [total, setTotal] = useState(0);
  const [buscar, setBuscar] = useState("");
  const [codigo, setCodigo] = useState("");
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);
  // El estudiante ve «Pagar» solo cuando ya se sabe si pagó este viaje.
  const [sabeSiPago, setSabeSiPago] = useState(false);

  function cargar(termino = buscar) {
    api.pagosDelViaje(viaje.id, termino)
      .then((datos) => {
        setPagos(datos.pagos);
        setPendientes(datos.pendientes ?? []);
        setTotal(datos.total);
        setMensaje(null);
      })
      .catch((falla) => setMensaje({ tipo: "error", texto: falla.causa }));
  }

  useEffect(() => {
    if (esChofer) {
      cargar("");
      return undefined;
    }
    if (!puedePagar) return undefined;
    // Al volver a la página, el estudiante ve otra vez su comprobante.
    let vigente = true;
    setSabeSiPago(false);
    api.miPago(viaje.id)
      .then(({ pago }) => {
        if (vigente && pago) setPagos([pago]);
      })
      // Si no se pudo consultar, igual puede pagar: el servidor no cobra dos veces (HU12-CA3).
      .catch(() => {})
      .finally(() => {
        if (vigente) setSabeSiPago(true);
      });
    return () => {
      vigente = false;
    };
  }, [viaje.id, esChofer, puedePagar]);

  async function pagar() {
    setEnviando(true);
    try {
      const { pago } = await api.pagarViaje(viaje.id, { id_cliente: idDePago() });
      setPagos((lista) => [pago, ...lista.filter((item) => item.id !== pago.id)]);
      setTotal((valor) => valor + pago.monto);
      setMensaje({ tipo: "exito", texto: "Pago registrado. Guarda tu comprobante." });
    } catch (falla) {
      setMensaje({ tipo: "error", texto: falla.causa });
    } finally {
      setEnviando(false);
    }
  }

  async function registrarEfectivo(enviar) {
    setEnviando(true);
    try {
      const { pago } = await enviar();
      setPendientes((lista) => lista.filter((p) => p.id !== pago.estudiante.id));
      setMensaje(null);
      setPagos((lista) => [pago, ...lista.filter((item) => item.id !== pago.id)]);
      setTotal((valor) => valor + pago.monto);
      return true;
    } catch (falla) {
      setMensaje({ tipo: "error", texto: falla.causa });
      return false;
    } finally {
      setEnviando(false);
    }
  }

  const marcarEfectivo = (estudiante) => registrarEfectivo(() => api.marcarPagoEnEfectivo(viaje.id, estudiante));

  async function marcarPorCodigo(evento) {
    evento.preventDefault();
    const valor = codigo.trim();
    if (!valor) return;
    if (await registrarEfectivo(() => api.marcarEfectivoPorCodigo(viaje.id, valor))) setCodigo("");
  }

  return (
    <section className="mt-5 rounded-xl bg-fondo p-4">
      <h3 className="font-semibold text-upb">Comprobantes del viaje</h3>
      {mensaje && <div className="mt-2"><Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso></div>}
      {puedePagar && !esChofer && sabeSiPago && !pagos.length && SE_PAGA.includes(viaje.estado) && (
        <Boton className="mt-3 w-full" onClick={pagar} disabled={enviando}>
          Pagar 5 créditos
        </Boton>
      )}
      {esChofer && (
        <>
          <div className="mt-3 flex gap-2">
            <input
              aria-label="Buscar comprobante"
              value={buscar}
              onChange={(e) => setBuscar(e.target.value)}
              placeholder="Código, nombre o comprobante"
              className="min-w-0 flex-1 rounded-lg border border-[#c9cfdc] bg-campo px-3 py-2"
            />
            <Boton variante="secundario" onClick={() => cargar()}>Buscar</Boton>
          </div>
          <p className="mt-2 text-sm text-suave">Total: {total} créditos</p>
          {pendientes.map(p => (
            <div key={p.id} className="mt-2 flex flex-wrap items-center justify-between gap-2">
              <span>{p.nombre} · {p.codigo}</span>
              <Boton variante="secundario" disabled={enviando} aria-label={`Marcar efectivo de ${p.nombre}`}
                onClick={() => marcarEfectivo(p.id)}>Marcar efectivo</Boton>
            </div>
          ))}
          <form className="mt-3" onSubmit={marcarPorCodigo}>
            <p className="text-sm text-suave">Si alguien subió sin usar la app, escribe su código para registrar su efectivo.</p>
            <div className="mt-1 flex gap-2">
              <input
                aria-label="Código del estudiante"
                value={codigo}
                onChange={(e) => setCodigo(e.target.value)}
                inputMode="numeric"
                placeholder="Código exacto"
                className="min-w-0 flex-1 rounded-lg border border-[#c9cfdc] bg-campo px-3 py-2"
              />
              <Boton type="submit" variante="secundario" disabled={enviando || !codigo.trim()} aria-label="Marcar efectivo por código">
                Marcar efectivo
              </Boton>
            </div>
          </form>
        </>
      )}
      {pagos.length > 0 && (
        <ul aria-label="Comprobantes" className="mt-2 divide-y divide-black/5">
          {pagos.map((pago) => (
            <li key={pago.id} className="flex flex-wrap items-center justify-between gap-2 py-2 text-sm">
              <span><strong>{pago.estudiante.nombre}</strong> · {pago.estudiante.codigo || "sin código"}</span>
              <span className="text-suave">{pago.estado} · {pago.monto}</span>
              {esChofer && pago.comprobante && <span className="w-full text-xs text-suave">{pago.comprobante}</span>}
              {puedePagar && (
                <div className="w-full space-y-1 break-words">
                  <p>Comprobante {pago.comprobante}</p>
                  <p>{pago.estudiante.correo}</p>
                  <p>{pago.ruta?.nombre} · Viaje {pago.viaje}</p>
                  {pago.pagado_en && <time dateTime={pago.pagado_en}>{new Date(pago.pagado_en).toLocaleString("es-BO", { timeZone: "America/La_Paz" })}</time>}
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
      {esChofer && !pagos.length && <p className="mt-2 text-sm text-suave">Aún no hay pagos.</p>}
    </section>
  );
}
