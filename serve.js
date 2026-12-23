// Serve the game on 127.0.0.1. Only these files are public.
const files = { "/": "index.html", "/play": "index.html", "/card.png": "card.png", "/bloom.png": "bloom.png", "/doom.wasm": "doom.wasm", "/doom1.wad": "doom1.wad", "/doom.blood": "doom.blood" }
const server = Bun.serve({
  hostname: "127.0.0.1",
  port: Number(process.env.PORT ?? 47935),
  fetch(req) {
    const name = files[new URL(req.url).pathname]
    if (!name) return new Response("Not found", { status: 404 })
    const type = name.endsWith(".blood") ? { "content-type": "text/plain; charset=utf-8" } : {}
    return new Response(Bun.file(import.meta.dir + "/" + name), { headers: { "cache-control": "no-cache", ...type } })
  },
})
console.log(server.url.href)