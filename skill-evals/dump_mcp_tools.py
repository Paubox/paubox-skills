"""Print the tools/list result of the @paubox/mcp stdio server as JSON.

Usage: python3 -I dump_mcp_tools.py <version> > _tools.json
Uses a dummy API key; tools/list makes no Paubox API calls.
"""
import json
import os
import subprocess
import sys

version = sys.argv[1]
env = dict(os.environ, PAUBOX_API_KEY="dummy-key-for-tools-list")
proc = subprocess.Popen(
    ["npx", "-y", f"@paubox/mcp@{version}"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    env=env, text=True, cwd="/tmp",
)


def send(msg):
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()


def read_id(want):
    for line in proc.stdout:
        line = line.strip()
        if not line.startswith("{"):
            continue
        msg = json.loads(line)
        if msg.get("id") == want:
            return msg
    raise SystemExit("server closed before answering")


send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
    "protocolVersion": "2025-06-18", "capabilities": {},
    "clientInfo": {"name": "tools-dump", "version": "1"}}})
read_id(1)
send({"jsonrpc": "2.0", "method": "notifications/initialized"})
send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
result = read_id(2)["result"]
proc.terminate()
print(json.dumps(result, indent=2))
