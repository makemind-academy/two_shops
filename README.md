# two-shops

One bundle, two shops; the shop's name never appears in the app, only in its config.

- Magazine: [One App, Two Shops](https://makemind.dev/en/field/one-app-two-shops)

## What is here

- `shop_server/` — Dart MCP server (`mcp_server` from pub.dev). It holds the data and the tools and serves the app's pages as `ui://` resources.
- `shop.mbd/` — the app as a folder of JSON: `manifest.json` and the pages under `ui/`. Nothing in it is compiled.
- `configs/` — one file per shop; the bundle never names one.
- `captures/` — screenshots taken from AppPlayer by `verify.py`.
- `verify.py`, `verify.sh` — the check.
- `exercise.py` — the lesson's exercise: a third shop from one new config file, written to a temporary folder.

## Open it in AppPlayer

Find the full path of dart with `which dart`, then add one server app per shop with that path as the command and `run <absolute path>/shop_server/bin/server.dart --config=../configs/riverside.json` (or `hilltop.json`) as the arguments. AppPlayer started from the Dock or Finder does not find `dart` by name alone. The server finds its own files from where it is, so no working folder is needed. The server serves its pages; the player draws them.

## Verify

```bash
bash verify.sh
```

Needs AppPlayer with the debug MCP on (see `tools/README.md`). The script gets the server's packages and runs `dart analyze`. Then it checks that `shop.mbd/ui/pages/counter.json` names no shop and that the server refuses an item outside the menu, opens Riverside and Hilltop in the player, adds an Americano and a Latte in each and checks the totals ($8.10 tax included, $10.45 with tax added), and writes `captures/`.
