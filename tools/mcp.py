"""Minimal client for the Unreal MCP HTTP server.

Usage:
  python mcp.py tools                         # list top-level tools
  python mcp.py call <tool> '<json args>'     # call a tool
  python mcp.py call <tool> @file.json        # args from file
"""
import json, sys, urllib.request, urllib.error, os

URL = "http://127.0.0.1:8000/mcp"
SESSION_FILE = os.path.join(os.path.dirname(__file__), ".mcp_session")
_id = 0


def post(payload, session=None):
    data = json.dumps(payload).encode("utf8")
    req = urllib.request.Request(URL, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    if session:
        req.add_header("Mcp-Session-Id", session)
    with urllib.request.urlopen(req, timeout=600) as r:
        sid = r.headers.get("Mcp-Session-Id")
        body = r.read().decode("utf8")
    if body.lstrip().startswith("event:") or body.lstrip().startswith("data:"):
        msgs = [json.loads(l[5:]) for l in body.splitlines() if l.startswith("data:")]
        body_obj = msgs[-1] if msgs else None
    else:
        body_obj = json.loads(body) if body.strip() else None
    return body_obj, sid


def rpc(method, params=None, session=None):
    global _id
    _id += 1
    msg = {"jsonrpc": "2.0", "id": _id, "method": method}
    if params is not None:
        msg["params"] = params
    return post(msg, session)


def get_session():
    if os.path.exists(SESSION_FILE):
        sid = open(SESSION_FILE).read().strip()
        try:
            res, _ = rpc("tools/list", {}, sid)
            if res and "error" not in res:
                return sid
        except urllib.error.HTTPError:
            pass
    res, sid = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                  "clientInfo": {"name": "claude-code-shell", "version": "1.0"}})
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    if sid:
        open(SESSION_FILE, "w").write(sid)
    return sid


def main():
    sid = get_session()
    if sys.argv[1] == "tools":
        res, _ = rpc("tools/list", {}, sid)
        for t in res["result"]["tools"]:
            print("-", t["name"], ":", t.get("description", "")[:300].replace("\n", " "))
            print("   schema:", json.dumps(t.get("inputSchema", {}))[:600])
    elif sys.argv[1] in ("call", "ts"):
        name = sys.argv[2]
        arg = sys.argv[3] if len(sys.argv) > 3 else "{}"
        args = json.load(open(arg[1:], encoding="utf8")) if arg.startswith("@") else json.loads(arg)
        if sys.argv[1] == "ts":
            # ts <toolset>.<tool> args  ->  call_tool wrapper
            toolset, tool = name.rsplit(".", 1)
            if not toolset.startswith("editor_toolset") and toolset[0].islower():
                toolset = "editor_toolset.toolsets." + toolset
            args = {"toolset_name": toolset, "tool_name": tool, "arguments": args}
            name = "call_tool"
        res, _ = rpc("tools/call", {"name": name, "arguments": args}, sid)
        if "error" in res:
            print("RPC ERROR:", json.dumps(res["error"], ensure_ascii=False, indent=1))
            return
        r = res["result"]
        if r.get("isError"):
            print("TOOL ERROR")
        if "structuredContent" in r:
            print(json.dumps(r["structuredContent"], ensure_ascii=False, indent=1))
        else:
            for c in r.get("content", []):
                print(c.get("text", c))


if __name__ == "__main__":
    main()
