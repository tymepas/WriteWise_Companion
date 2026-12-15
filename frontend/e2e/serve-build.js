// Serves the production build. No dependencies, no backend, no AI provider.
//
//   node e2e/serve-build.js                    browser tests: /api answers 503 unless a test intercepts it
//   node e2e/serve-build.js --mock --port=4180 local preview: /api answers with labelled synthetic responses
const http = require("http");
const fs = require("fs");
const path = require("path");

const arg = (name) => process.argv.find((a) => a.startsWith(`--${name}`));
const MOCK = Boolean(arg("mock"));
const PORT = Number((arg("port") || "").split("=")[1] || process.env.E2E_PORT || 4173);
const ROOT = path.resolve(__dirname, "..", "build");
const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".ico": "image/x-icon",
  ".map": "application/json",
};

if (!fs.existsSync(path.join(ROOT, "index.html"))) {
  console.error("frontend/build is missing. Run `npm run build` first.");
  process.exit(1);
}

function json(res, status, body) {
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(JSON.stringify(body));
}

// Preview only: synthetic responses. Conversation replies carry mock: true, so the interface
// shows its "Demo data" badge; Writing Studio output is prefixed with a visible label.
function mockApi(req, res, urlPath) {
  const mocks = require("./mocks");
  let raw = "";
  req.on("data", (chunk) => { raw += chunk; });
  req.on("end", () => {
    let body = {};
    try { body = JSON.parse(raw || "{}"); } catch { /* answered below */ }
    setTimeout(() => {
      if (urlPath === "/api/conversation/turn") {
        const base = body.instruction ? mocks.conversationRefined : mocks.conversationInitial;
        return json(res, 200, { ...base, mock: true });
      }
      if (urlPath === "/api/generate") {
        return json(res, 200, { ...mocks.generateResult, output: `[Preview mock] ${mocks.generateResult.output}` });
      }
      return json(res, 404, { detail: "Not available in the preview." });
    }, 900); // long enough to see the loading states
  });
}

http
  .createServer((req, res) => {
    const urlPath = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
    if (urlPath.startsWith("/api/")) {
      if (MOCK && req.method === "POST") return mockApi(req, res, urlPath);
      return json(res, 503, { detail: "No backend in browser tests: the request was not intercepted." });
    }
    let file = path.join(ROOT, urlPath);
    if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
      file = path.join(ROOT, "index.html");
    }
    res.writeHead(200, { "Content-Type": TYPES[path.extname(file)] || "application/octet-stream" });
    fs.createReadStream(file).pipe(res);
  })
  .listen(PORT, "127.0.0.1", () =>
    console.log(`Serving ${ROOT} on http://127.0.0.1:${PORT}${MOCK ? " with MOCK API responses (synthetic, no AI service)" : ""}`));
