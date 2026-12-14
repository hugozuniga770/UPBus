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
  it("HU12-CA5 el chofer marca efectivo solo a un pasajero pendiente", async () => {
    document.cookie = "csrftoken=abc123; path=/";
    const ana = { id: 7, nombre: "Ana", codigo: "70006" };
    servidorFalso({
      "GET /api/viajes/17/pagos": [200, { pagos: [PAGO], pendientes: [ana], total: 5 }],
      "POST /api/viajes/17/pagos/efectivo": [201, { pago: { ...PAGO, id: 10, estudiante: ana, estado: "pagó en efectivo", medio: "efectivo" } }],
    });
    render(<PagosDelViaje viaje={VIAJE} esChofer />);
    await userEvent.click(await screen.findByRole("button", { name: "Marcar efectivo de Ana" }));
    expect(await screen.findByText(/pagó en efectivo/)).toBeVisible();
    expect(screen.queryByRole("button", { name: /Marcar efectivo de/ })).toBeNull();
    expect(screen.getByText("Total: 10 créditos")).toBeVisible();
  });
  it("HU12-CA1 permite pagar cinco créditos y muestra el comprobante", async () => {
    document.cookie = "csrftoken=abc123; path=/";
    const fetchFalso = servidorFalso({
      "GET /api/viajes/17/mi-pago": [200, { pago: null }],
      "POST /api/viajes/17/pagos": [201, { pago: PAGO }],
    });

    render(<PagosDelViaje viaje={VIAJE} puedePagar />);
    await userEvent.click(await screen.findByRole("button", { name: "Pagar 5 créditos" }));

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

  it("el estudiante vuelve a ver su comprobante y no le ofrece pagar otra vez", async () => {
    servidorFalso({
      "GET /api/viajes/17/mi-pago": [200, { pago: { ...PAGO, comprobante: "PAGO-47B0E586E596" } }],
    });

    render(<PagosDelViaje viaje={VIAJE} puedePagar />);

    expect(await screen.findByText("Comprobante PAGO-47B0E586E596")).toBeVisible();
    expect(screen.queryByRole("button", { name: "Pagar 5 créditos" })).toBeNull();
  });

  it("también se paga al final, con el viaje terminado (C-47)", async () => {
    servidorFalso({ "GET /api/viajes/17/mi-pago": [200, { pago: null }] });

    render(<PagosDelViaje viaje={{ ...VIAJE, estado: "terminado" }} puedePagar />);

    expect(await screen.findByRole("button", { name: "Pagar 5 créditos" })).toBeVisible();
  });

  it("el chofer marca efectivo por código a quien subió sin la app (C-47)", async () => {
    document.cookie = "csrftoken=abc123; path=/";
    const lucia = { id: 8, nombre: "Lucía", codigo: "70006" };
    const fetchFalso = servidorFalso({
      "GET /api/viajes/17/pagos": [200, { pagos: [], pendientes: [], total: 0 }],
      "POST /api/viajes/17/pagos/efectivo": [201, { pago: { ...PAGO, id: 11, estudiante: lucia, estado: "pagó en efectivo", medio: "efectivo" } }],
    });

    render(<PagosDelViaje viaje={VIAJE} esChofer />);
    await userEvent.type(await screen.findByRole("textbox", { name: "Código del estudiante" }), "70006");
    await userEvent.click(screen.getByRole("button", { name: "Marcar efectivo por código" }));

    expect(await screen.findByText(/pagó en efectivo/)).toBeVisible();
    expect(screen.getByText("Total: 5 créditos")).toBeVisible();
    const [, envio] = fetchFalso.mock.calls.find(([url, opciones]) => url === "/api/viajes/17/pagos/efectivo" && opciones?.method === "POST");
    expect(JSON.parse(envio.body)).toEqual({ codigo: "70006" });
  });
});
