const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");
const ts = require("typescript");
function files(dir) {
  return fs
    .readdirSync(dir, { withFileTypes: true })
    .flatMap((e) =>
      e.isDirectory()
        ? files(path.join(dir, e.name))
        : e.name.endsWith(".ts")
          ? [path.join(dir, e.name)]
          : [],
    );
}
test("solid: DI boundaries and repository abstraction (structural evidence, not formal proof)", () => {
  const all = files(process.env.BOOK_SOURCE).map((p) => ({
    path: p,
    text: fs.readFileSync(p, "utf8"),
  }));
  const controller = all.find((f) => /books?\.controller\.ts$/.test(f.path));
  const service = all.find((f) => /books?\.service\.ts$/.test(f.path));
  assert.ok(controller && service, "thin book controller and service required");
  for (const file of [controller, service]) {
    const tree = ts.createSourceFile(
      file.path,
      file.text,
      ts.ScriptTarget.Latest,
      true,
    );
    const classes = tree.statements.filter(ts.isClassDeclaration);
    const injected = classes.some((c) =>
      c.members.some(
        (m) => ts.isConstructorDeclaration(m) && m.parameters.length > 0,
      ),
    );
    assert.ok(injected, file.path + " must use constructor DI");
    assert.ok(
      !/new\s+\w*(?:Repository|Service)\s*\(/.test(file.text),
      "do not instantiate dependencies directly",
    );
  }
  assert.ok(
    !/\bMap\s*</.test(controller.text),
    "storage does not belong in controllers",
  );
  assert.ok(
    all.some((f) =>
      /(?:abstract\s+class|interface)\s+\w*(?:Repository|Store)\b/.test(f.text),
    ),
    "repository abstraction required",
  );
  assert.ok(
    /@Injectable\s*\(/.test(service.text),
    "service must be injectable",
  );
});
