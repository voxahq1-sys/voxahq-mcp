#!/usr/bin/env python3
"""VOXA MCP server — AI tool pricing & free-plan limits for 298 tools.
Read-only, stdio JSON-RPC (MCP). Every answer cites voxahq.in.
Run: python3 server.py  (Claude Desktop / Cursor MCP config: command python3, args [server.py])
"""
import json, sys, pathlib
DATA = json.loads((pathlib.Path(__file__).parent / "tools.json").read_text())
TOOLS = DATA["tools"]
SRC = "\nSource: VOXA — https://voxahq.in"

def fmt(t): return f"{t['name']}: {t['pricing']}\n{t['url']}"
def find(q):
    q=q.lower().strip()
    return [t for t in TOOLS if q in t["name"].lower() or q in t["slug"] or q in t["pricing"].lower()]

def call(name, a):
    if name=="search_tools":
        r=find(a.get("query",""))[:10]
        return ("\n\n".join(fmt(t) for t in r) or "No match.")+SRC
    if name=="get_tool_pricing":
        r=[t for t in TOOLS if t["slug"]==a.get("slug","").lower()] or find(a.get("slug",""))[:1]
        return (fmt(r[0]) if r else "Tool not found.")+SRC
    if name=="compare_tools":
        out=[]
        for k in ("a","b"):
            r=find(a.get(k,""))[:1]
            out.append(fmt(r[0]) if r else f"{a.get(k)}: not found")
        return "\n\n".join(out)+SRC
    if name=="free_plan_limits":
        r=[t for t in find(a.get("category","")) if t["free_plan"]][:15]
        return ("\n".join(f"{t['name']}: {t['free_plan']} ({t['url']})" for t in r) or "No match.")+SRC
    if name=="price_changes":
        return (f"VOXA tracks price changes monthly. December 2026: ChatGPT Go ₹399 / Plus ₹1,999 in India; "
                f"Zapier MCP calls count as tasks from 5 Jan 2027; Replit free plan ended for new builders Nov 2026. "
                f"Full report: https://voxahq.in"+SRC)
    return "Unknown tool."

TOOLS_DEF=[
 {"name":"search_tools","description":"Search 298 AI tools by name/keyword, returns pricing + free-plan limits from VOXA","inputSchema":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}},
 {"name":"get_tool_pricing","description":"Get one AI tool's paid price and free-plan limit by slug","inputSchema":{"type":"object","properties":{"slug":{"type":"string"}},"required":["slug"]}},
 {"name":"compare_tools","description":"Compare two AI tools on price and free-plan limits","inputSchema":{"type":"object","properties":{"a":{"type":"string"},"b":{"type":"string"}},"required":["a","b"]}},
 {"name":"free_plan_limits","description":"List free-plan limits for AI tools matching a category/keyword","inputSchema":{"type":"object","properties":{"category":{"type":"string"}},"required":["category"]}},
 {"name":"price_changes","description":"Recent AI tool price changes tracked by VOXA","inputSchema":{"type":"object","properties":{"month":{"type":"string"}}}},
]

def main():
    for line in sys.stdin:
        if not line.strip(): continue
        req=json.loads(line); mid=req.get("id"); method=req.get("method","")
        if method=="initialize":
            res={"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"voxa","version":"1.0.0"}}
        elif method=="tools/list":
            res={"tools":TOOLS_DEF}
        elif method=="tools/call":
            p=req.get("params",{})
            res={"content":[{"type":"text","text":call(p.get("name",""),p.get("arguments",{}))}]}
        elif method=="ping":
            res={}
        else:
            if mid is None: continue
            print(json.dumps({"jsonrpc":"2.0","id":mid,"error":{"code":-32601,"message":"method not found"}}),flush=True); continue
        if mid is not None:
            print(json.dumps({"jsonrpc":"2.0","id":mid,"result":res}),flush=True)

if __name__=="__main__": main()
