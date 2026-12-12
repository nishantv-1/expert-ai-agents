const assert = require("node:assert/strict");
const path = require("node:path");
const { test } = require("node:test");
const { plainToInstance } = require("class-transformer");
const { validate } = require("class-validator");
const { ModulesContainer } = require("@nestjs/core");
const { createApplication } = require(
  path.join(process.env.BOOK_BUILD, "main.js"),
);
const good = { title: "Dune", author: "Frank Herbert", isbn: "9780441172719" };
const other = {
  title: "Clean Code",
  author: "Robert Martin",
  isbn: "9780132350884",
};
const options = { whitelist: true, forbidNonWhitelisted: true };
function dto(kind) {
  const file = kind === "create" ? "create-book.dto.js" : "update-book.dto.js";
  return require(path.join(process.env.BOOK_BUILD, "books/dto", file))[
    kind === "create" ? "CreateBookDto" : "UpdateBookDto"
  ];
}
async function errors(kind, data) {
  return validate(plainToInstance(dto(kind), data), options);
}
async function app(t) {
  const instance = await createApplication();
  await instance.listen(0, "127.0.0.1");
  t.after(() => instance.close());
  return instance;
}
async function request(instance, method, route, data) {
  const response = await fetch((await instance.getUrl()) + route, {
    method,
    headers: { "content-type": "application/json" },
    ...(data === undefined ? {} : { body: JSON.stringify(data) }),
  });
  return { status: response.status, body: await response.json() };
}
async function create(instance, data = good) {
  const result = await request(instance, "POST", "/books", data);
  assert.equal(result.status, 201);
  return result.body;
}
function book(actual, expected) {
  assert.ok(
    actual.id !== undefined &&
      actual.id !== null &&
      String(actual.id).length > 0,
  );
  for (const key of ["title", "author", "isbn"])
    assert.equal(actual[key], expected[key]);
}

test("unit: valid create DTO", async () => {
  assert.equal((await errors("create", good)).length, 0);
});
test("unit: required nonblank string fields", async () => {
  for (const data of [
    {},
    { ...good, title: "" },
    { ...good, title: "   " },
    { ...good, author: "  " },
    { ...good, title: 42 },
    { ...good, author: null },
  ]) {
    assert.ok((await errors("create", data)).length > 0, JSON.stringify(data));
  }
});
test("unit: ISBN-13 checksum and type", async () => {
  for (const isbn of [
    "9780441172718",
    "123",
    "abcdefghijklm",
    9780441172719,
    null,
  ]) {
    assert.ok((await errors("create", { ...good, isbn })).length > 0);
  }
});
test("unit: partial update and invalid nullable/unknown fields", async () => {
  assert.equal((await errors("update", { title: "New title" })).length, 0);
  for (const data of [
    { title: null },
    { author: "  " },
    { isbn: null },
    { id: "override" },
    { unknown: true },
  ]) {
    assert.ok((await errors("update", data)).length > 0, JSON.stringify(data));
  }
});

test("integration: Nest DI contains book service and repository providers", async (t) => {
  const instance = await app(t);
  const values = [...instance.get(ModulesContainer).values()]
    .flatMap((m) => [...m.providers.values()])
    .map((p) => p.instance)
    .filter(Boolean);
  assert.ok(values.some((v) => /book.*service/i.test(v.constructor.name)));
  assert.ok(values.some((v) => /repository/i.test(v.constructor.name)));
});
test("integration: create retrieve update through real Nest pipeline", async (t) => {
  const instance = await app(t);
  const created = await create(instance);
  assert.deepEqual(
    (await request(instance, "GET", "/books/" + created.id)).body,
    created,
  );
  const patched = await request(instance, "PATCH", "/books/" + created.id, {
    author: "Updated",
  });
  assert.equal(patched.status, 200);
  book(patched.body, { ...good, author: "Updated" });
});
test("integration: in-memory state is isolated per app instance", async (t) => {
  const first = await app(t);
  await create(first);
  const second = await app(t);
  assert.deepEqual((await request(second, "GET", "/books")).body, []);
});

test("api: creates trimmed book with generated id", async (t) => {
  const instance = await app(t);
  const created = await create(instance, {
    ...good,
    title: "  Dune  ",
    author: " Frank Herbert ",
  });
  book(created, good);
});
test("api: list returns created books", async (t) => {
  const instance = await app(t);
  const a = await create(instance);
  const b = await create(instance, other);
  const result = await request(instance, "GET", "/books");
  assert.equal(result.status, 200);
  assert.equal(result.body.length, 2);
  assert.ok(result.body.some((v) => v.id === a.id));
  assert.ok(result.body.some((v) => v.id === b.id));
});
test("api: retrieves existing book", async (t) => {
  const instance = await app(t);
  const a = await create(instance);
  const result = await request(instance, "GET", "/books/" + a.id);
  assert.equal(result.status, 200);
  assert.deepEqual(result.body, a);
});
test("api: missing GET and PATCH return 404", async (t) => {
  const instance = await app(t);
  assert.equal((await request(instance, "GET", "/books/missing")).status, 404);
  assert.equal(
    (await request(instance, "PATCH", "/books/missing", { title: "Valid" }))
      .status,
    404,
  );
});
test("api: invalid create DTOs return 400", async (t) => {
  const instance = await app(t);
  for (const data of [
    {},
    { ...good, title: "" },
    { ...good, title: "  " },
    { ...good, author: null },
    { ...good, author: 4 },
    { ...good, unknown: true },
  ]) {
    assert.equal(
      (await request(instance, "POST", "/books", data)).status,
      400,
      JSON.stringify(data),
    );
  }
});
test("api: invalid ISBN checksum returns 400", async (t) => {
  const instance = await app(t);
  assert.equal(
    (
      await request(instance, "POST", "/books", {
        ...good,
        isbn: "9780441172718",
      })
    ).status,
    400,
  );
});
test("api: duplicate create returns 409", async (t) => {
  const instance = await app(t);
  await create(instance);
  assert.equal((await request(instance, "POST", "/books", good)).status, 409);
});
test("api: update uniqueness and own ISBN", async (t) => {
  const instance = await app(t);
  const a = await create(instance);
  const b = await create(instance, other);
  assert.equal(
    (await request(instance, "PATCH", "/books/" + b.id, { isbn: a.isbn }))
      .status,
    409,
  );
  assert.equal(
    (await request(instance, "PATCH", "/books/" + a.id, { isbn: a.isbn }))
      .status,
    200,
  );
  book((await request(instance, "GET", "/books/" + b.id)).body, other);
});
test("api: partial updates preserve omitted fields and id", async (t) => {
  const instance = await app(t);
  const a = await create(instance);
  const result = await request(instance, "PATCH", "/books/" + a.id, {
    title: "  New Dune  ",
  });
  assert.equal(result.status, 200);
  book(result.body, { ...good, title: "New Dune" });
  assert.equal(result.body.id, a.id);
});
test("api: invalid update DTOs return 400 and preserve data", async (t) => {
  const instance = await app(t);
  const a = await create(instance);
  for (const data of [
    { title: null },
    { title: " " },
    { author: 3 },
    { isbn: "9780441172718" },
    { id: "override" },
    { unknown: true },
  ]) {
    assert.equal(
      (await request(instance, "PATCH", "/books/" + a.id, data)).status,
      400,
      JSON.stringify(data),
    );
    book((await request(instance, "GET", "/books/" + a.id)).body, good);
  }
});
