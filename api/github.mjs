import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PROJECTS_PATH = path.resolve(__dirname, "..", "config", "projects.json");

const ALLOWED_PATTERNS = [
  /^\/repos\/[^/]+\/[^/]+$/,
  /^\/repos\/[^/]+\/[^/]+\/pulls$/,
  /^\/repos\/[^/]+\/[^/]+\/issues$/,
  /^\/repos\/[^/]+\/[^/]+\/commits\/[^/]+\/check-runs$/,
  /^\/repos\/[^/]+\/[^/]+\/contents\/.+$/,
];

function hasUnsafePathChars(raw) {
  return (
    raw.includes("..") ||
    /%2e/i.test(raw) ||
    raw.includes("?") ||
    raw.includes("#") ||
    raw.includes("\\")
  );
}

function loadAllowedRepos() {
  try {
    const data = JSON.parse(fs.readFileSync(PROJECTS_PATH, "utf8"));
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

export function validateGithubPath(rawPath, allowedRepos = loadAllowedRepos()) {
  if (typeof rawPath !== "string" || !rawPath.startsWith("/repos/")) {
    return { ok: false };
  }
  if (hasUnsafePathChars(rawPath)) {
    return { ok: false };
  }
  if (!ALLOWED_PATTERNS.some((re) => re.test(rawPath))) {
    return { ok: false };
  }

  let parsed;
  try {
    parsed = new URL(rawPath, "https://api.github.com");
  } catch {
    return { ok: false };
  }

  if (parsed.origin !== "https://api.github.com") {
    return { ok: false };
  }
  if (hasUnsafePathChars(parsed.pathname)) {
    return { ok: false };
  }
  if (!ALLOWED_PATTERNS.some((re) => re.test(parsed.pathname))) {
    return { ok: false };
  }

  const parts = parsed.pathname.split("/").filter(Boolean);
  const repoSlug = parts.length >= 3 ? `${parts[1]}/${parts[2]}` : "";
  if (!allowedRepos.includes(repoSlug)) {
    return { ok: false };
  }

  return { ok: true, url: parsed };
}

export default async function handler(req, res) {
  if (req.method !== "GET") {
    return res.status(405).json({ error: "Method Not Allowed" });
  }

  const rawPath = req.query?.path;
  const check = validateGithubPath(rawPath);
  if (!check.ok) {
    return res.status(404).json({ error: "Not Found" });
  }

  const state = req.query?.state;
  if (state === "open" || state === "closed" || state === "all") {
    check.url.searchParams.set("state", state);
  }

  const token = process.env.GITHUB_READ_TOKEN;
  const headers = {
    Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  try {
    const upstream = await fetch(check.url.toString(), { headers });
    const text = await upstream.text();
    res.status(upstream.status);
    res.setHeader("Content-Type", upstream.headers.get("content-type") || "application/json");
    return res.send(text);
  } catch {
    return res.status(502).json({ error: "Upstream request failed" });
  }
}
