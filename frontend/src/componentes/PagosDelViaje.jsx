import { useEffect, useState } from "react";

import { api } from "../api/cliente.js";
import Aviso from "./Aviso.jsx";
import Boton from "./Boton.jsx";

function idDePago() {
  return globalThis.crypto?.randomUUID?.() ?? `pago-${Date.now()}-${Math.random()}`;
}

/** HU-12: pagar durante el viaje o revisar los comprobantes al terminar. */
export default function PagosDelViaje({ viaje, esChofer, puedePagar }) {
  const [pagos, setPagos] = useState([]);
  const [pendientes, setPendientes] = useState([]);
  const [total, setTotal] = useState(0);
  const [buscar, setBuscar] = useState("");
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);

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
    if (esChofer) cargar("");
  }, [viaje.id, esChofer]);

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

  async function marcarEfectivo(estudiante) {
    setEnviando(true);
    try {
      const { pago } = await api.marcarPagoEnEfectivo(viaje.id, estudiante);
      setPendientes(lista => lista.filter(p => p.id !== estudiante));
      setMensaje(null);
      setPagos((lista) => [pago, ...lista.filter((item) => item.id !== pago.id)]);
      setTotal((valor) => valor + pago.monto);
    } catch (falla) {
      setMensaje({ tipo: "error", texto: falla.causa });
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section className="mt-5 rounded-xl bg-fondo p-4">
      <h3 className="font-semibold text-upb">Comprobantes del viaje</h3>
      {mensaje && <div className="mt-2"><Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso></div>}
      {puedePagar && !pagos.length && viaje.estado === "en_curso" && (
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
              placeholder="Código o nombre"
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
        </>
      )}
      {pagos.length > 0 && (
        <ul aria-label="Comprobantes" className="mt-2 divide-y divide-black/5">
          {pagos.map((pago) => (
            <li key={pago.id} className="flex flex-wrap items-center justify-between gap-2 py-2 text-sm">
              <span><strong>{pago.estudiante.nombre}</strong> · {pago.estudiante.codigo || "sin código"}</span>
              <span className="text-suave">{pago.estado} · {pago.monto}</span>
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
