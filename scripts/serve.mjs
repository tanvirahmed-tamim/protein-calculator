import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { extname, join, normalize, resolve, sep } from "node:path";

const root = resolve("dist");
const port = Number(process.env.PORT || 4173);

const types = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".webmanifest": "application/manifest+json; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".ico": "image/x-icon"
};

async function findFile(urlPath) {
  const decoded = decodeURIComponent(urlPath.split("?")[0].split("#")[0]);
  const safe = normalize(decoded).replace(/^([/\\])+/, "").replace(/[/\\]+$/, "");
  let target = resolve(join(root, safe));
  if (target !== root && !target.startsWith(root + sep)) return null;

  try {
    const info = await stat(target);
    if (info.isFile()) return target;
    if (info.isDirectory()) {
      // Prefer a clean-URL file such as guides.html over a directory index.
      const cleanUrl = `${target}.html`;
      try {
        const cleanInfo = await stat(cleanUrl);
        if (cleanInfo.isFile()) return cleanUrl;
      } catch {
        // Fall through to the directory index.
      }
      target = join(target, "index.html");
    }
  } catch {
    if (!extname(target)) {
      target = `${target}.html`;
      try {
        const info = await stat(target);
        if (info.isFile()) return target;
      } catch {
        return null;
      }
    } else {
      return null;
    }
  }

  try {
    const info = await stat(target);
    return info.isFile() ? target : null;
  } catch {
    return null;
  }
}

const server = createServer(async (request, response) => {
  const file = await findFile(request.url || "/");
  if (!file) {
    response.writeHead(404, { "content-type": "text/plain; charset=utf-8" });
    response.end("404 Not found");
    return;
  }

  try {
    const body = await readFile(file);
    response.writeHead(200, {
      "content-type": types[extname(file)] || "application/octet-stream",
      "cache-control": "no-store"
    });
    response.end(body);
  } catch {
    response.writeHead(500, { "content-type": "text/plain; charset=utf-8" });
    response.end("500 Server error");
  }
});

server.listen(port, () => {
  console.log(`Serving dist/ at http://localhost:${port}`);
});
