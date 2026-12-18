import { mkdir, readdir, stat, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";

import { defineConfig } from "vite";

const ASSEMBLY_PATH = resolve(
  "public/assets/assemblies/module-to-deadweight.json",
);
const ASSETS_PATH = resolve("public/assets");
const ASSET_AUTOLOAD_LOG_PATH = resolve(
  "logs/assets-autoload.log",
);

interface DiscoveredAsset {
  id: string;
  label: string;
  url: string;
  thumbnail: string;
}

async function discoverAssets(): Promise<DiscoveredAsset[]> {
  const entries = await readdir(ASSETS_PATH, {
    withFileTypes: true,
  });
  const assets: DiscoveredAsset[] = [];
  const logLines: string[] = [];

  for (const entry of entries) {
    if (
      !entry.isDirectory() ||
      entry.name === "assemblies" ||
      entry.name.startsWith("__")
    ) {
      continue;
    }

    const id = entry.name;
    const dir = resolve(ASSETS_PATH, id);
    const glbPath = resolve(dir, `${id}.glb`);
    const thumbnailPath = resolve(dir, `${id}-render.png`);
    const missing: string[] = [];

    try {
      if (!(await stat(glbPath)).isFile()) {
        missing.push(`${id}.glb`);
      }
    } catch {
      missing.push(`${id}.glb`);
    }

    try {
      if (!(await stat(thumbnailPath)).isFile()) {
        missing.push(`${id}-render.png`);
      }
    } catch {
      missing.push(`${id}-render.png`);
    }

    if (missing.length > 0) {
      logLines.push(
        `${new Date().toISOString()} ${id}: missing ${missing.join(", ")}`,
      );
      continue;
    }

    assets.push({
      id,
      label: id.replaceAll("-", " "),
      url: `/assets/${id}/${id}.glb`,
      thumbnail: `/assets/${id}/${id}-render.png`,
    });
  }

  await writeAssetAutoloadLog(
    logLines.length > 0 ? `${logLines.join("\n")}\n` : "",
  );

  return assets.sort((a, b) => a.id.localeCompare(b.id));
}

async function writeAssetAutoloadLog(
  message: string,
): Promise<void> {
  await mkdir(dirname(ASSET_AUTOLOAD_LOG_PATH), {
    recursive: true,
  });
  await writeFile(
    ASSET_AUTOLOAD_LOG_PATH,
    message,
    "utf8",
  );
}

export default defineConfig({
  plugins: [
    {
      name: "assembly-editor-save",
      configureServer(server) {
        server.middlewares.use(
          "/__asset-catalog/discover",
          (_req, res) => {
            void (async () => {
              try {
                const assets = await discoverAssets();
                res.setHeader(
                  "Content-Type",
                  "application/json",
                );
                res.end(JSON.stringify(assets));
              } catch (error) {
                await writeAssetAutoloadLog(
                  `${new Date().toISOString()} discovery failed: ${String(error)}\n`,
                );
                res.statusCode = 500;
                res.end("Asset discovery failed");
              }
            })();
          },
        );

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
