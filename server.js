import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 8080;
const HOST = process.env.K_SERVICE ? "0.0.0.0" : "127.0.0.1";

const STATIC_FILES = new Map([
  ["/", { file: "index.html", type: "text/html; charset=utf-8", cache: "public, max-age=300" }],
  ["/index.html", { file: "index.html", type: "text/html; charset=utf-8", cache: "public, max-age=300" }],
  ["/manifest.webmanifest", { file: "manifest.webmanifest", type: "application/manifest+json; charset=utf-8", cache: "public, max-age=3600" }],
  ["/sw.js", { file: "sw.js", type: "application/javascript; charset=utf-8", cache: "no-cache" }],
  ["/icons/icon-192.png", { file: "icons/icon-192.png", type: "image/png", cache: "public, max-age=86400" }],
  ["/icons/icon-512.png", { file: "icons/icon-512.png", type: "image/png", cache: "public, max-age=86400" }],
  ["/icons/apple-touch-icon.png", { file: "icons/apple-touch-icon.png", type: "image/png", cache: "public, max-age=86400" }],
]);

// Pre-load static assets in memory for instant Cloud Run responses
const BUFFER_CACHE = new Map();
for (const [route, meta] of STATIC_FILES.entries()) {
  const fullPath = path.join(__dirname, meta.file);
  if (fs.existsSync(fullPath)) {
    BUFFER_CACHE.set(route, fs.readFileSync(fullPath));
  }
}

const server = http.createServer((req, res) => {
  const urlPath = (req.url || "/").split("?")[0];
  const meta = STATIC_FILES.get(urlPath) || STATIC_FILES.get("/");
  const buf = BUFFER_CACHE.get(urlPath) || BUFFER_CACHE.get("/");

  if (!buf) {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("Not Found");
    return;
  }

  const headers = {
    "Content-Type": meta.type,
    "Cache-Control": meta.cache,
    "Content-Length": buf.length,
    "X-Content-Type-Options": "nosniff",
  };
  if (urlPath === "/sw.js") {
    headers["Service-Worker-Allowed"] = "/";
  }

  res.writeHead(200, headers);
  if (req.method === "HEAD") {
    res.end();
  } else {
    res.end(buf);
  }
});

server.listen(PORT, HOST, () => {
  console.log(`Durar Nahj al-Balagha PWA listening on http://localhost:${PORT}`);
});
