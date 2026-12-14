import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { servidorFalso } from "../pruebas/servidorFalso.js";
import CambiosDeRuta from "./CambiosDeRuta.jsx";

const RUTA = {
  id: 1,
  nombre: "Ruta Norte",
  punto_de_partida: "Sevilla",
  nota: "",
  horarios: [{ id: 10, sentido: "ingreso", salida: "06:40", llegada_limite: "07:20" }],
};

describe("CambiosDeRuta (HU-16)", () => {
  it("propone un cambio y muestra su estado, ocultando llegada_limite al chofer", async () => {
    document.cookie = "csrftoken=abc123; path=/";
    const cambioPendiente = {
      id: 5,
      nombre: "Ruta Norte Rápida",
      punto_de_partida: "Sevilla",
      nota: "Tráfico ligero",
      salida: "06:50",
      estado: "pendiente",
    };
    const fetchFalso = servidorFalso({
      "GET /api/rutas/1/cambios": [200, { cambios: [cambioPendiente] }],
      "POST /api/rutas/1/cambios": [201, { cambio: cambioPendiente }],
    });

    render(<CambiosDeRuta ruta={RUTA} esAdmin={false} puedeProponer={true} />);

    expect(screen.queryByText(/07:20/)).toBeNull();
    await userEvent.clear(screen.getByLabelText("Nombre"));
    await userEvent.type(screen.getByLabelText("Nombre"), "Ruta Norte Rápida");
    await userEvent.click(screen.getByRole("button", { name: "Proponer cambio" }));

    expect(await screen.findByText("pendiente")).toBeInTheDocument();
    expect(fetchFalso).toHaveBeenCalledWith(
      "/api/rutas/1/cambios",
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("permite al administrador ver llegada_limite y aprobar o rechazar", async () => {
    document.cookie = "csrftoken=abc123; path=/";
    servidorFalso({
      "GET /api/rutas/1/cambios": [
        200,
        {
          cambios: [
            {
              id: 8,
              nombre: "Ruta Norte",
              punto_de_partida: "Sevilla",
              nota: "",
              salida: "06:40",
              estado: "pendiente",
            },
          ],
        },
      ],
      "POST /api/cambios-ruta/8/aprobar": [
        200,
        { cambio: { id: 8, nombre: "Ruta Norte", estado: "aprobado" } },
      ],
    });

    render(<CambiosDeRuta ruta={RUTA} esAdmin={true} puedeProponer={true} />);

    expect(await screen.findByText(/07:20/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Aprobar" }));
    expect(await screen.findByText("Cambio aprobado.")).toBeInTheDocument();
  });

  it("muestra la causa exacta si el servidor rechaza", async () => {
    document.cookie = "csrftoken=abc123; path=/";
    servidorFalso({
      "GET /api/rutas/1/cambios": [200, { cambios: [] }],
      "POST /api/rutas/1/cambios": [
        400,
        { causa: "no puedes cambiar la hora de llegada a la U" },
      ],
    });

    render(<CambiosDeRuta ruta={RUTA} esAdmin={false} puedeProponer={true} />);
    await userEvent.click(screen.getByRole("button", { name: "Proponer cambio" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "no puedes cambiar la hora de llegada a la U",
    );
  });
});