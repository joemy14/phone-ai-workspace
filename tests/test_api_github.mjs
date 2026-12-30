import test from "node:test";
import assert from "node:assert/strict";
import handler from "../api/github.mjs";

function createRes() {
  return {
    statusCode: 200,
    headers: {},
    body: null,
    status(code) {
      this.statusCode = code;
      return this;
    },
    setHeader(k, v) {
      this.headers[k] = v;
    },
    json(obj) {
      this.body = JSON.stringify(obj);
      return this;
    },
    send(text) {
      this.body = String(text);
      return this;
    },
  };
}

async function withFetch(stub, fn) {
  const orig = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async (...args) => {
    calls++;
    return stub(...args);
  };
  try {
    await fn(() => calls);
  } finally {
    globalThis.fetch = orig;
  }
}

test("POST returns 405 and fetch is never called", async () => {
  await withFetch(async () => new Response("{}"), async (calls) => {
    const res = createRes();
    await handler({ method: "POST", query: { path: "/repos/joemy14/phone-ai-workspace" } }, res);
    assert.equal(res.statusCode, 405);
    assert.equal(calls(), 0);
  });
});

test("unlisted repo returns 404 and fetch is never called", async () => {
  await withFetch(async () => new Response("{}"), async (calls) => {
    const res = createRes();
    await handler({ method: "GET", query: { path: "/repos/evil/other-repo" } }, res);
    assert.equal(res.statusCode, 404);
    assert.equal(calls(), 0);
  });
});

test("traversal contents/../../../users/x returns 404 and fetch is never called", async () => {
  await withFetch(async () => new Response("{}"), async (calls) => {
    const res = createRes();
    await handler(
      { method: "GET", query: { path: "/repos/joemy14/phone-ai-workspace/contents/../../../users/x" } },
      res
    );
    assert.equal(res.statusCode, 404);
    assert.equal(calls(), 0);
  });
});

test("encoded traversal %2e%2e returns 404 and fetch is never called", async () => {
  await withFetch(async () => new Response("{}"), async (calls) => {
    const res = createRes();
    await handler(
      { method: "GET", query: { path: "/repos/joemy14/phone-ai-workspace/contents/%2e%2e/%2e%2e/users/x" } },
      res
    );
    assert.equal(res.statusCode, 404);
    assert.equal(calls(), 0);
  });
});

test("query string in path returns 404 and fetch is never called", async () => {
  await withFetch(async () => new Response("{}"), async (calls) => {
    const res = createRes();
    await handler(
      { method: "GET", query: { path: "/repos/joemy14/phone-ai-workspace/contents/README.md?foo=bar" } },
      res
    );
    assert.equal(res.statusCode, 404);
    assert.equal(calls(), 0);
  });
});

test("valid contents path calls fetch once and response never contains token", async () => {
  const secret = "ghp_SUPER_SECRET_TEST_TOKEN_12345";
  process.env.GITHUB_READ_TOKEN = secret;
  try {
    await withFetch(
      async (url) => {
        assert.equal(url, "https://api.github.com/repos/joemy14/phone-ai-workspace/contents/README.md");
        return new Response(JSON.stringify({ name: "README.md" }), {
          status: 200,
          headers: { "content-type": "application/json" },
        });
      },
      async (calls) => {
        const res = createRes();
        await handler(
          { method: "GET", query: { path: "/repos/joemy14/phone-ai-workspace/contents/README.md" } },
          res
        );
        assert.equal(res.statusCode, 200);
        assert.equal(calls(), 1);
        assert.equal(res.body.includes(secret), false);
      }
    );
  } finally {
    delete process.env.GITHUB_READ_TOKEN;
  }
});
