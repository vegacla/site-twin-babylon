import "./style.css";

import { createApp } from "./app/create-app";

const canvas =
  document.querySelector<HTMLCanvasElement>(
    "#game",
  );

if (!canvas) {
  throw new Error(
    "No se encontró el canvas #game",
  );
}

const app = createApp(canvas);

app.start();

window.addEventListener(
  "beforeunload",
  () => {
    app.dispose();
  },
);
