import { Catalogue, SHARED } from "interface/catalogue";
import { createRoot } from "react-dom/client";
import "../tokens.css";
import { OWN } from "./groups.ts";

const place = document.getElementById("root");
if (place) {
  createRoot(place).render(<Catalogue title="Crucible: the parts" groups={{ ...SHARED, ...OWN }} />);
}
