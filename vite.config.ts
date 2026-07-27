import { writeFile } from "node:fs/promises";
import { resolve } from "node:path";

import { defineConfig } from "vite";

const ASSEMBLY_PATH = resolve(
  "public/assets/assemblies/module-to-deadweight.json",
);

export default defineConfig({
  plugins: [
    {
      name: "assembly-editor-save",
      configureServer(server) {
        server.middlewares.use(
          "/__assembly-editor/save",
          (req, res) => {
            if (req.method !== "POST") {
              res.statusCode = 405;
              res.end("Method not allowed");
              return;
            }

            let body = "";
            req.setEncoding("utf8");
            req.on("data", (chunk) => {
              body += chunk;
            });
            req.on("end", () => {
              void (async () => {
                try {
                  JSON.parse(body);
                  await writeFile(ASSEMBLY_PATH, body, "utf8");
                  res.statusCode = 204;
                  res.end();
                } catch {
                  res.statusCode = 400;
                  res.end("Invalid assembly JSON");
                }
              })();
            });
          },
        );
      },
    },
  ],
  server: {
    port: 5173,
    strictPort: true,
  },
});
