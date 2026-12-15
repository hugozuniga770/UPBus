import { useEffect, useState } from "react";

import { api } from "../api/cliente.js";
import Aviso from "./Aviso.jsx";

// Los estudiantes confirman mientras el chofer mira la pantalla: se vuelve a consultar.
const SEGUNDOS_ENTRE_CONSULTAS = 15;

/** HU-17: cantidad de confirmados, parada de cada uno y aviso si aviso_minimo está activo. */
export default function ConfirmadosDelViaje({ viajeId }) {
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let vigente = true;
    setError("");
    const consultar = () => {
      api
        .confirmadosViaje(viajeId)
        .then((respuesta) => {
          if (!vigente) return;
          setDatos(respuesta);
          setError("");
        })
        .catch((falla) => {
          if (vigente) setError(falla.causa);
        });
    };
    consultar();
    const intervalo = setInterval(consultar, SEGUNDOS_ENTRE_CONSULTAS * 1000);
    return () => {
      vigente = false;
      clearInterval(intervalo);
    };
  }, [viajeId]);

  if (error) {
    return (
      <section className="mt-4 rounded-xl bg-fondo p-3" aria-label="Confirmados del viaje">
        <Aviso tipo="error">{error}</Aviso>
      </section>
    );
  }

  if (!datos) return null;

  const confirmados = datos.confirmados ?? [];
  const total = datos.total_confirmados ?? confirmados.length;
  const mostrarAvisoMinimo = Boolean(datos.aviso_minimo);
  const textoAvisoMinimo = typeof datos.aviso_minimo === "string"
    ? datos.aviso_minimo
    : `Aviso de mínimo: ${total} confirmados.`;

  return (
    <section className="mt-4 rounded-xl bg-fondo p-3" aria-label="Confirmados del viaje">
      <p className="text-sm font-semibold text-upb">
        Confirmados: {total}
      </p>
      {mostrarAvisoMinimo && (
        <div className="mt-2">
          <Aviso tipo="alerta">{textoAvisoMinimo}</Aviso>
        </div>
      )}
      <ul className="mt-2 space-y-1.5 text-sm">
        {confirmados.map((item) => (
          <li key={item.id} className="rounded-lg bg-white px-3 py-1.5">
            <strong>{item.estudiante?.nombre}</strong> · Sube en <span>{item.parada?.nombre}</span>
          </li>
        ))}
        {!confirmados.length && (
          <li className="text-xs text-suave">No hay pasajeros confirmados todavía.</li>
        )}
      </ul>
    </section>
  );
}