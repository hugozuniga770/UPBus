import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import PagosDelViaje from "./PagosDelViaje.jsx";
import { servidorFalso } from "../pruebas/servidorFalso.js";

const VIAJE = { id: 17, estado: "en_curso" };
const PAGO = {
  id: 9,
  estudiante: { id: 4, nombre: "Ismael", codigo: "70004" },
  monto: 5,
  estado: "pagado",
  medio: "creditos",
};

describe("Pagos del viaje (HU-12)", () => {
  it("HU12-CA1 permite pagar cinco créditos y muestra el comprobante", async () => {
    document.cookie = "csrftoken=abc123; path=/";
    const fetchFalso = servidorFalso({
      "POST /api/viajes/17/pagos": [201, { pago: PAGO }],
    });

    render(<PagosDelViaje viaje={VIAJE} puedePagar />);
    await userEvent.click(screen.getByRole("button", { name: "Pagar 5 créditos" }));

    expect(await screen.findByText("Pago registrado. Guarda tu comprobante.")).toBeInTheDocument();
    expect(screen.getByText("Ismael")).toBeInTheDocument();
    expect(fetchFalso).toHaveBeenCalledWith(
      "/api/viajes/17/pagos",
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("HU12-CA4 busca los comprobantes del chofer", async () => {
    servidorFalso({
      "GET /api/viajes/17/pagos": [200, { pagos: [PAGO], total: 5 }],
      "GET /api/viajes/17/pagos?buscar=Ismael": [200, { pagos: [PAGO], total: 5 }],
    });

    render(<PagosDelViaje viaje={VIAJE} esChofer />);
    expect(await screen.findByText("Total: 5 créditos")).toBeInTheDocument();
    await userEvent.type(screen.getByRole("textbox", { name: "Buscar comprobante" }), "Ismael");
    await userEvent.click(screen.getByRole("button", { name: "Buscar" }));
    await waitFor(() => expect(screen.getByText("Ismael")).toBeInTheDocument());
  });
});
