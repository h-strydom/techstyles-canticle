import { createRoot } from "react-dom/client";
import { Catalogue } from "./catalogue.tsx";

const place = document.getElementById("catalogue");
if (place) {
  createRoot(place).render(<Catalogue />);
}
