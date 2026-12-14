import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import Mapa from "./Mapa.jsx";

// Solo interesa a quién le pide el mapa los mosaicos.
vi.mock("react-leaflet", () => ({
  MapContainer: ({ children }) => <div>{children}</div>,
  TileLayer: ({ url }) => <div data-testid="mosaicos" data-url={url} />,
  useMap: () => ({}),
  useMapEvents: () => ({}),
}));

describe("Mapa", () => {
  it("pide los mosaicos a tile.openstreetmap.org, sin los subdominios a, b y c", () => {
    render(<Mapa />);

    expect(screen.getByTestId("mosaicos")).toHaveAttribute(
      "data-url",
      "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    );
  });
});
