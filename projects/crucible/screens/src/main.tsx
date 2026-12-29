import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./app.tsx";
import { openDoor } from "./door.ts";
import "interface/base.css";
import "./app.css";

const place = document.getElementById("root");
if (place !== null) {
  createRoot(place).render(
    <StrictMode>
      <App door={openDoor()} />
    </StrictMode>,
  );
}
