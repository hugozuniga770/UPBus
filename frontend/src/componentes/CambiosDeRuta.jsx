import { useCallback, useEffect, useState } from "react";

import { api } from "../api/cliente.js";
import Aviso from "./Aviso.jsx";
import Boton from "./Boton.jsx";

/** HU-16: proponer cambios de ruta/horario, listar estados y aprobar/rechazar (admin). */
export default function CambiosDeRuta({ ruta, esAdmin, puedeProponer, alActualizarRuta }) {
  const [cambios, setCambios] = useState([]);
  const [nombre, setNombre] = useState("");
  const [puntoDePartida, setPuntoDePartida] = useState("");
  const [nota, setNota] = useState("");
  const [horarioId, setHorarioId] = useState("");
  const [salida, setSalida] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [resolviendoId, setResolviendoId] = useState(null);
  const [error, setError] = useState("");
  const [mensaje, setMensaje] = useState("");

  const cargarCambios = useCallback(async () => {
    if (!ruta?.id) return;
    try {
      const datos = await api.cambiosRuta(ruta.id);
      setCambios(datos.cambios ?? []);
    } catch (falla) {
      setError(falla.causa);
    }
  }, [ruta?.id]);

  useEffect(() => {
    setError("");
    setMensaje("");
    setNombre(ruta?.nombre ?? "");
    setPuntoDePartida(ruta?.punto_de_partida ?? "");
    setNota(ruta?.nota ?? "");
    const primerHorario = ruta?.horarios?.[0] ?? null;
    setHorarioId(primerHorario ? String(primerHorario.id) : "");
    setSalida(primerHorario?.salida ?? "");
    cargarCambios();
  }, [ruta, cargarCambios]);

  if (!ruta || (!puedeProponer && !esAdmin)) return null;

  function alCambiarHorario(evento) {
    const idSeleccionado = evento.target.value;
    setHorarioId(idSeleccionado);
    const encontrado = (ruta.horarios ?? []).find((h) => String(h.id) === idSeleccionado);
    if (encontrado?.salida) setSalida(encontrado.salida);
  }

  async function proponer(evento) {
    evento.preventDefault();
    setEnviando(true);
    setError("");
    setMensaje("");
    const payload = {
      nombre: nombre.trim(),
      punto_de_partida: puntoDePartida.trim(),
      nota: nota.trim(),
    };
    if (horarioId) payload.horario = Number(horarioId);
    if (salida.trim()) payload.salida = salida.trim();

    try {
      const { cambio } = await api.proponerCambioRuta(ruta.id, payload);
      setMensaje(
        cambio?.estado === "aprobado"
          ? "Cambio aplicado de inmediato."
          : "Cambio enviado en estado pendiente.",
      );
      await cargarCambios();
      alActualizarRuta?.();
    } catch (falla) {
      setError(falla.causa);
    } finally {
      setEnviando(false);
    }
  }

  async function resolver(cambioId, accion) {
    setResolviendoId(cambioId);
    setError("");
    setMensaje("");
    try {
      if (accion === "aprobar") {
        await api.aprobarCambioRuta(cambioId);
        setMensaje("Cambio aprobado.");
      } else {
        await api.rechazarCambioRuta(cambioId);
        setMensaje("Cambio rechazado.");
      }
      await cargarCambios();
      alActualizarRuta?.();
    } catch (falla) {
      setError(falla.causa);
    } finally {
      setResolviendoId(null);
    }
  }

  return (
    <section className="mt-4 rounded-2xl border border-upb/15 bg-fondo p-3" aria-label="Cambios de ruta">
      <h3 className="font-titulo text-sm font-bold text-upb">Cambios de ruta</h3>

      {esAdmin && (
        <div className="mt-2 rounded-xl bg-white p-2.5 text-xs text-tinta">
          <p className="font-semibold text-upb">Hora de llegada (llegada_limite)</p>
          <ul className="mt-1 space-y-1">
            {(ruta.horarios ?? []).map((h) => (
              <li key={h.id}>
                {h.salida}: {h.llegada_limite ?? "—"}
              </li>
            ))}
          </ul>
        </div>
      )}

      {error && <div className="mt-2"><Aviso tipo="error">{error}</Aviso></div>}
      {mensaje && <div className="mt-2"><Aviso tipo="exito">{mensaje}</Aviso></div>}

      {puedeProponer && (
        <form onSubmit={proponer} className="mt-2.5 space-y-2 rounded-xl bg-white p-2.5">
          <label className="block text-xs font-semibold text-upb">
            Nombre
            <input
              type="text"
              value={nombre}
              onChange={(e) => setNombre(e.target.value)}
              className="mt-1 w-full rounded-lg border border-black/15 px-2.5 py-1.5 text-sm text-tinta"
            />
          </label>
          <label className="block text-xs font-semibold text-upb">
            Punto de partida
            <input
              type="text"
              value={puntoDePartida}
              onChange={(e) => setPuntoDePartida(e.target.value)}
              className="mt-1 w-full rounded-lg border border-black/15 px-2.5 py-1.5 text-sm text-tinta"
            />
          </label>
          <label className="block text-xs font-semibold text-upb">
            Nota
            <input
              type="text"
              value={nota}
              onChange={(e) => setNota(e.target.value)}
              className="mt-1 w-full rounded-lg border border-black/15 px-2.5 py-1.5 text-sm text-tinta"
            />
          </label>
          <div className="grid grid-cols-2 gap-2">
            <label className="block text-xs font-semibold text-upb">
              Horario
              <select
                value={horarioId}
                onChange={alCambiarHorario}
                className="mt-1 w-full rounded-lg border border-black/15 bg-white px-2 py-1.5 text-sm text-tinta"
              >
                {(ruta.horarios ?? []).map((h) => (
                  <option key={h.id} value={h.id}>
                    {h.salida}
                  </option>
                ))}
              </select>
            </label>
            <label className="block text-xs font-semibold text-upb">
              Salida
              <input
                type="time"
                value={salida}
                onChange={(e) => setSalida(e.target.value)}
                className="mt-1 w-full rounded-lg border border-black/15 px-2 py-1.5 text-sm text-tinta"
              />
            </label>
          </div>
          <Boton type="submit" disabled={enviando} className="w-full py-1.5 text-sm">
            {enviando ? "Enviando..." : "Proponer cambio"}
          </Boton>
        </form>
      )}

      <ul className="mt-3 space-y-2" aria-label="Lista de cambios de ruta">
        {cambios.map((cambio) => (
          <li key={cambio.id} className="rounded-xl bg-white p-2.5 text-xs shadow-xs">
            <div className="flex items-center justify-between gap-2">
              <span className="font-semibold text-tinta">
                {cambio.nombre || ruta.nombre}
                {cambio.salida ? ` · Salida ${cambio.salida}` : ""}
              </span>
              <span className="rounded-full bg-fondo px-2 py-0.5 font-semibold text-upb">
                {cambio.estado}
              </span>
            </div>
            {cambio.punto_de_partida && <p className="mt-1 text-suave">Partida: {cambio.punto_de_partida}</p>}
            {cambio.nota && <p className="mt-0.5 text-suave">Nota: {cambio.nota}</p>}
            {esAdmin && cambio.estado === "pendiente" && (
              <div className="mt-2 flex gap-2">
                <Boton
                  disabled={resolviendoId === cambio.id}
                  onClick={() => resolver(cambio.id, "aprobar")}
                  className="flex-1 py-1 text-xs"
                >
                  Aprobar
                </Boton>
                <Boton
                  variante="peligro"
                  disabled={resolviendoId === cambio.id}
                  onClick={() => resolver(cambio.id, "rechazar")}
                  className="flex-1 py-1 text-xs"
                >
                  Rechazar
                </Boton>
              </div>
            )}
          </li>
        ))}
        {!cambios.length && (
          <li className="text-xs text-suave">No hay cambios registrados para esta ruta.</li>
        )}
      </ul>
    </section>
  );
}