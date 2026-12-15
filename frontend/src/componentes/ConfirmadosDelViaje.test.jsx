import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { servidorFalso } from "../pruebas/servidorFalso.js";
import ConfirmadosDelViaje from "./ConfirmadosDelViaje.jsx";

describe("ConfirmadosDelViaje (HU-17)", () => {
  it("muestra el total de confirmados, la parada de cada uno y el aviso de mínimo", async () => {
    servidorFalso({
      "GET /api/viajes/17/confirmados": [
        200,
        {
          total_confirmados: 2,
          aviso_minimo: true,
          confirmados: [
            { id: 1, estudiante: { id: 10, nombre: "Ismael" }, parada: { id: 2, nombre: "Sevilla" } },
            { id: 2, estudiante: { id: 11, nombre: "Camila" }, parada: { id: 3, nombre: "Petrol" } },
          ],
        },
      ],
    });

    render(<ConfirmadosDelViaje viajeId={17} />);

    expect(await screen.findByText("Confirmados: 2")).toBeInTheDocument();
    expect(screen.getByText("Ismael")).toBeInTheDocument();
    expect(screen.getByText("Sevilla")).toBeInTheDocument();
    expect(screen.getByText("Camila")).toBeInTheDocument();
    expect(screen.getByText("Petrol")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent(/Aviso de mínimo/i);
  });

  it("muestra la causa si el servidor rechaza ver el viaje", async () => {
    servidorFalso({
      "GET /api/viajes/17/confirmados": [403, { causa: "este viaje no es tuyo" }],
    });

    render(<ConfirmadosDelViaje viajeId={17} />);

    expect(await screen.findByRole("alert")).toHaveTextContent("este viaje no es tuyo");
  });
});