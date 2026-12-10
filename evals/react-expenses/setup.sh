# node_modules installed once per lockfile into a cache, then copied in (a symlink would put deps outside Vite's served root).
set -eu
lock=$(sha256sum pnpm-lock.yaml | cut -c1-16)
cache="$HOME/.cache/unelos-factory/react-expenses-$lock"
if [ ! -d "$cache/node_modules" ]; then
  work=$(mktemp -d); cp package.json pnpm-lock.yaml "$work/"
  (cd "$work" && pnpm install --frozen-lockfile --prefer-offline --config.node-linker=hoisted >/dev/null)
  mkdir -p "$cache"; mv "$work/node_modules" "$cache/"; rm -rf "$work"
fi
cp -a "$cache/node_modules" .
