#!/bin/sh
# Put the game on https://bloom.vogel.dev. Run ./build.sh first.
set -e
cd "$(dirname "$0")"
rm -rf dist && mkdir -p dist/site
cp index.html doom.wasm doom1.wad card.png bloom.png dist/site
cp Caddyfile dist
for f in index.html doom.wasm doom1.wad; do
  brotli -q 11 -w 24 -k dist/site/$f
  gzip -9nk dist/site/$f
done
cat > dist/Dockerfile <<'E'
FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY site /srv
EXPOSE 8080
E
vserve deploy dist --name bloom --port 8080 --domain bloom.vogel.dev --cpus 1 --memory 256m "$@"
