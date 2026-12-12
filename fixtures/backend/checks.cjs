const assert = require("node:assert/strict");
const http = require("node:http");
const path = require("node:path");
const { test } = require("node:test");
const target = process.env.BACKEND_FIXTURE;
const { greeting } = require(path.join(target, "greeting.cjs"));
const { createServer } = require(path.join(target, "server.cjs"));

test("unit: trims surrounding whitespace", () => {
  assert.equal(greeting("  Ada  "), "Hello, Ada!");
});
test("unit: defaults empty or blank name to Guest", () => {
  assert.equal(greeting(""), "Hello, Guest!");
  assert.equal(greeting("   "), "Hello, Guest!");
});
test("unit: preserves internal spaces and Unicode", () => {
  assert.equal(greeting("  Zoë Smith  "), "Hello, Zoë Smith!");
});
test("integration: server uses greeting service", async (t) => {
  const server = createServer();
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  t.after(() => new Promise((resolve) => server.close(resolve)));
  const result = await request(server, "/greet?name=%20Ada%20");
  assert.equal(result.status, 200);
  assert.deepEqual(result.body, { message: "Hello, Ada!" });
});
test("api: default name contract", async (t) => {
  const server = await listening(t);
  assert.deepEqual((await request(server, "/greet")).body, {
    message: "Hello, Guest!",
  });
});
test("api: missing route returns 404", async (t) => {
  const server = await listening(t);
  assert.equal((await request(server, "/missing")).status, 404);
});
test("api: non-GET returns 405", async (t) => {
  const server = await listening(t);
  assert.equal((await request(server, "/greet", "POST")).status, 405);
});

async function listening(t) {
  const server = createServer();
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  t.after(() => new Promise((resolve) => server.close(resolve)));
  return server;
}

function request(server, route, method = "GET") {
  return new Promise((resolve, reject) => {
    const req = http.request(
      {
        hostname: "127.0.0.1",
        port: server.address().port,
        path: route,
        method,
      },
      (res) => {
        let body = "";
        res.on("data", (chunk) => {
          body += chunk;
        });
        res.on("end", () =>
          resolve({ status: res.statusCode, body: JSON.parse(body) }),
        );
      },
    );
    req.on("error", reject);
    req.end();
  });
}
