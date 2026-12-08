#!/usr/bin/env python3
"""two-shops exercise: a third shop is one new config file.

Writes a config for a third shop, Harbour, into a temporary folder, then starts
the unchanged shop_server once per shop (Riverside, Hilltop, Harbour). Each
server gets the same order (one Americano, two Lattes), and the script prints
the tax line, the tax and the amount due, plus a hash of the counter screen
each server hands out. No code or bundle file is changed.

usage: python3 exercise.py      (needs dart on PATH)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "shop_server", "bin", "server.dart")

HARBOUR = {
    "shopName": "Harbour",
    "currency": "$",
    "taxPercent": 8,
    "taxIncluded": False,
    "openHours": "06:30 - 15:00",
    "accent": "#0f766e",
    "menu": [
        {"sku": "AM", "name": "Americano", "price": 400},
        {"sku": "LA", "name": "Latte", "price": 460},
        {"sku": "BG", "name": "Bagel", "price": 350},
    ],
}


class Stdio:
    """The smallest MCP client: one JSON-RPC message per line over stdin/stdout."""

    def __init__(self, args):
        self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True)
        self.next_id = 1
        self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "exercise", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def request(self, method, params):
        rid = self.next_id
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        for line in self.p.stdout:
            msg = json.loads(line)
            if msg.get("id") == rid:
                if "error" in msg:
                    sys.exit(f"{method}: {msg['error']}")
                return msg["result"]
        sys.exit(f"{method}: the server closed before answering")

    def tool(self, name, args=None):
        result = self.request("tools/call", {"name": name, "arguments": args or {}})
        return json.loads(result["content"][0]["text"])

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=10)


def main():
    subprocess.run(["dart", "pub", "get"], cwd=os.path.join(HERE, "shop_server"),
                   stdout=subprocess.DEVNULL, check=True)
    with tempfile.TemporaryDirectory() as tmp:
        harbour = os.path.join(tmp, "harbour.json")
        with open(harbour, "w") as f:
            json.dump(HARBOUR, f, indent=2)
        shops = [
            ("riverside", os.path.join(HERE, "configs", "riverside.json")),
            ("hilltop", os.path.join(HERE, "configs", "hilltop.json")),
            ("harbour (new config)", harbour),
        ]
        print("same order in each shop: Americano, Latte, Latte")
        for label, config in shops:
            c = Stdio(["dart", "run", SERVER, f"--config={config}"])
            for sku in ("AM", "LA", "LA"):
                c.tool("counter.add", {"sku": sku})
            s = c.tool("counter.state")
            screen = c.request("resources/read", {"uri": "ui://pages/counter"})
            digest = hashlib.sha256(screen["contents"][0]["text"].encode()).hexdigest()[:12]
            c.close()
            print(f"{label:22} {s['taxNote']:40} tax {s['tax']:6} due {s['due']:7} screen sha256 {digest}")


if __name__ == "__main__":
    main()
