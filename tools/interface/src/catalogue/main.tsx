import { createRoot } from "react-dom/client";
import { Catalogue, SHARED } from "./catalogue.tsx";

const place = document.getElementById("root");
if (place) {
  createRoot(place).render(<Catalogue title="The shared parts" groups={SHARED} />);
}
