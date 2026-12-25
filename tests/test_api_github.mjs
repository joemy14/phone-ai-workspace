import assert from "node:assert/strict";
import test from "node:test";
import handler from "../api/github.js";

function mockRes() {
  const res = {
    statusCode: 200,
    body: null,
    status(code) {
      this.statusCode = code;
      return this;
    },
    json(payload) {
      this.body = payload;
      return this;
    },
  };
  return res;
}

test("returns 405 on POST", async () => {
  const res = mockRes();
  await handler({ method: "POST", query: {} }, res);
  assert.equal(res.statusCode, 405);
});

test("returns 404 for unlisted repo", async () => {
  const res = mockRes();
  await handler(
    { method: "GET", query: { path: "/repos/someone/not-allowed" } },
    res
  );
  assert.equal(res.statusCode, 404);
});

test("returns 404 for disallowed endpoint", async () => {
  const res = mockRes();
  await handler(
    {
      method: "GET",
      query: { path: "/repos/joemy14/phone-ai-workspace/actions/secrets" },
    },
    res
  );
  assert.equal(res.statusCode, 404);
});

test("proxies allowed GET without leaking token", async () => {
  const originalFetch = global.fetch;
  process.env.GITHUB_READ_TOKEN = "fake-secret-token";
  global.fetch = async () => ({
    status: 200,
    json: async () => ({ name: "phone-ai-workspace" }),
  });

  try {
    const res = mockRes();
    await handler(
      { method: "GET", query: { path: "/repos/joemy14/phone-ai-workspace" } },
      res
    );
    assert.equal(res.statusCode, 200);
    assert.equal(res.body.name, "phone-ai-workspace");
    assert.equal(JSON.stringify(res.body).includes("fake-secret-token"), false);
  } finally {
    global.fetch = originalFetch;
    delete process.env.GITHUB_READ_TOKEN;
  }
});
