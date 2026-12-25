import fs from "node:fs";
import path from "node:path";

const ALLOWED_REPOS = new Set(
  JSON.parse(
    fs.readFileSync(path.join(process.cwd(), "config", "projects.json"), "utf8")
  )
);

const ALLOWED_PATHS = [
  /^\/repos\/([^/]+\/[^/]+)$/,
  /^\/repos\/([^/]+\/[^/]+)\/pulls$/,
  /^\/repos\/([^/]+\/[^/]+)\/issues$/,
  /^\/repos\/([^/]+\/[^/]+)\/commits\/[^/]+\/check-runs$/,
  /^\/repos\/([^/]+\/[^/]+)\/contents\/.+$/,
];

export default async function handler(req, res) {
  if (req.method !== "GET") {
    return res.status(405).json({ error: "Method not allowed" });
  }

  const endpoint = req.query.path;
  if (!endpoint || typeof endpoint !== "string") {
    return res.status(400).json({ error: "Missing path parameter" });
  }

  const match = ALLOWED_PATHS.map((re) => endpoint.match(re)).find(Boolean);
  if (!match) {
    return res.status(404).json({ error: "Endpoint not allowed" });
  }

  const repo = match[1];
  if (!ALLOWED_REPOS.has(repo)) {
    return res.status(404).json({ error: "Repo not allowed" });
  }

  const token = process.env.GITHUB_READ_TOKEN;
  const headers = {
    Accept: "application/vnd.github+json",
    "User-Agent": "phone-ai-workspace-board",
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const url = new URL(`https://api.github.com${endpoint}`);
  for (const [k, v] of Object.entries(req.query)) {
    if (k !== "path" && typeof v === "string") {
      url.searchParams.set(k, v);
    }
  }

  try {
    const ghRes = await fetch(url, { headers });
    const data = await ghRes.json();
    return res.status(ghRes.status).json(data);
  } catch {
    return res.status(502).json({ error: "GitHub request failed" });
  }
}
