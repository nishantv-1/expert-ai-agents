const http = require("node:http");
const { greeting } = require("./greeting.cjs");

function createServer() {
  return http.createServer((request, response) => {
    const url = new URL(request.url, "http://127.0.0.1");
    response.setHeader("content-type", "application/json");
    if (request.method !== "GET") {
      response
        .writeHead(405)
        .end(JSON.stringify({ error: "method not allowed" }));
    } else if (url.pathname !== "/greet") {
      response.writeHead(404).end(JSON.stringify({ error: "not found" }));
    } else {
      response.end(
        JSON.stringify({
          message: greeting(url.searchParams.get("name") || ""),
        }),
      );
    }
  });
}

module.exports = { createServer };
