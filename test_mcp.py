"""Offline tests for the MCP support in serve.py (fake task session, no model calls
except a stubbed one). Run: uv run --with openai==3.26.1 --with websockets==15.0.1 python test_mcp.py"""
import asyncio, json, os, sys, types
os.environ.setdefault("MODEL_NAME", "gemini-3.8-flash")
os.environ.setdefault("OPENAI_API_KEY", "x")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openai
import serve, taskbridge

SIMPLE = {"$schema": "http://json-schema.org/draft-07/schema#", "type": "object",
          "properties": {"path": {"type": "string"}}, "required": ["path"]}
COMPLEX = {"type": "object", "$defs": {"P": {"type": "string"}},
           "properties": {"path": {"$ref": "#/$defs/P"}}}

class FakeSession:
    def __init__(self, ntools=3, fail=False, schema=SIMPLE, servers=None, tool_name="doc.read{i}"):
        self.mcp_servers = servers if servers is not None else [
            {"name": "apps", "url": "http://127.0.0.1:8000/mcp/", "transport": "streamable-http"}]
        self.workdir = "/app"; self.logs = []; self.ntools = ntools; self.fail = fail
        self.schema = schema; self.tool_name = tool_name
        self.expire_next_call = False; self.inits = 0; self.instruction = "task"; self.final_message = ""
        self.stateless = False; self.rpc_error_next_call = None; self.calls = 0
    async def log(self, t): self.logs.append(t)
    async def usage(self, *a): pass
    def time_left(self): return None
    async def http(self, url, method, headers, body, timeout_sec=120):
        if self.fail:
            raise taskbridge.TaskError("connection refused")
        msg = json.loads(body); m = msg["method"]
        if "id" not in msg:
            return {"ok": True, "status": 202, "headers": {}, "body": b"", "truncated": False}
        if m == "initialize":
            self.inits += 1
            res = {"protocolVersion": "2025-06-18", "capabilities": {}, "serverInfo": {"name": "stub"}}
        elif m == "tools/list":
            res = {"tools": [{"name": self.tool_name.format(i=i), "description": "Read a project document " + "x" * 600,
                              "inputSchema": self.schema} for i in range(self.ntools)]}
        elif m == "tools/call":
            self.calls += 1
            if self.rpc_error_next_call:
                err, self.rpc_error_next_call = self.rpc_error_next_call, None
                sse = "data: " + json.dumps({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32000, "message": err}}) + "\n\n"
                return {"ok": True, "status": 200, "headers": {}, "body": sse.encode(), "truncated": False}
            if self.expire_next_call:
                self.expire_next_call = False
                return {"ok": True, "status": 404, "headers": {}, "body": b"session expired", "truncated": False}
            a = msg["params"]
            res = {"content": [{"type": "text", "text": f"called {a['name']} with {json.dumps(a['arguments'])}"}]}
        sse = "event: message\ndata: " + json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": res}) + "\n\n"
        headers = {} if self.stateless else {"Mcp-Session-Id": f"s{self.inits}"}
        return {"ok": True, "status": 200, "headers": headers, "body": sse.encode(), "truncated": False}

class Fake400(openai.APIError):
    """A 400 from the endpoint, without needing an HTTP client to build it."""
    def __init__(self, message):
        Exception.__init__(self, message)
        self.status_code = 400

def call(name, **args):
    return {"name": name, "arguments": json.dumps(args)}

async def main():
    # small simple catalog -> direct tools
    s = FakeSession(3)
    reg = await serve.connect_mcp(s)
    tools, prompt, direct = serve.mcp_offer(reg)
    names = [t["function"]["name"] for t in tools]
    assert direct and names == ["apps__doc_read0", "apps__doc_read1", "apps__doc_read2"], names
    assert "$schema" not in tools[0]["function"]["parameters"]
    out = await serve.run_tool(s, call("apps__doc_read1", path="a.pdf"), reg)
    assert "doc.read1" in out, out
    print("1 direct mode ok")
    # large catalog -> mcp_find / mcp_call
    s2 = FakeSession(200)
    reg2 = await serve.connect_mcp(s2)
    tools2, prompt2, direct2 = serve.mcp_offer(reg2)
    assert not direct2 and [t["function"]["name"] for t in tools2] == ["mcp_find", "mcp_call"]
    assert "apps: apps__doc_read0" in prompt2
    f = await serve.run_tool(s2, call("mcp_find", query="apps__doc_read7"), reg2)
    assert f.startswith("apps__doc_read7"), f
    assert "doc.read7" in await serve.run_tool(s2, call("mcp_call", tool="apps__doc_read7", arguments={"path": "b"}), reg2)
    assert "doc.read7" in await serve.run_tool(s2, call("mcp_call", tool="apps__doc_read7", arguments='{"path": "c"}'), reg2)
    assert (await serve.run_tool(s2, call("mcp_call", tool="nope", arguments={}), reg2)).startswith("error")
    print("2 catalog mode ok")
    # Finding 1a: a complex schema forces catalog mode even for a small catalog
    s5 = FakeSession(2, schema=COMPLEX)
    reg5 = await serve.connect_mcp(s5)
    t5, p5, d5 = serve.mcp_offer(reg5)
    assert not d5 and [t["function"]["name"] for t in t5] == ["mcp_find", "mcp_call"]
    assert not serve.simple_schema({"type": "object", "additionalProperties": {"type": "string"}})
    assert serve.simple_schema({"type": "object", "additionalProperties": False,
                                "properties": {"a": {"anyOf": [{"type": "string"}, {"type": "null"}]}}})
    print("3 complex schema -> catalog ok")
    # Finding 2: malformed server entry is skipped, healthy server still found
    s6 = FakeSession(2, servers=[{"name": "broken"}, "not-a-dict",
                                 {"name": "apps", "url": "http://127.0.0.1:8000/mcp/"}])
    reg6 = await serve.connect_mcp(s6)
    assert list(reg6) == ["apps__doc_read0", "apps__doc_read1"], list(reg6)
    assert sum("unavailable" in l for l in s6.logs) == 2, s6.logs
    print("4 malformed server entries skipped ok")
    # Finding 3: names starting with a digit get a prefix
    s7 = FakeSession(1, servers=[{"name": "3d", "url": "http://127.0.0.1:8000/mcp/"}], tool_name="render")
    reg7 = await serve.connect_mcp(s7)
    assert list(reg7) == ["t_3d__render"], list(reg7)
    print("5 leading-digit names prefixed ok")
    # Finding 4: expired session (HTTP 404) -> re-initialize and retry once
    s8 = FakeSession(1)
    reg8 = await serve.connect_mcp(s8)
    s8.expire_next_call = True
    out8 = await serve.run_tool(s8, call("apps__doc_read0", path="x"), reg8)
    assert "doc.read0" in out8 and s8.inits == 2, (out8, s8.inits)
    print("6 expired session recovered ok")
    # Finding 5: inner arguments must be an object
    for bad in ("[]", [], 5, "[1]"):
        r = await serve.run_tool(s2, call("mcp_call", tool="apps__doc_read7", arguments=bad), reg2)
        assert r.startswith("error"), (bad, r)
    for ok in (None, "", {}):
        r = await serve.run_tool(s2, call("mcp_call", tool="apps__doc_read7", arguments=ok), reg2)
        assert "doc.read7" in r, (ok, r)
    print("7 inner argument validation ok")
    # unavailable server and no servers
    s3 = FakeSession(3, fail=True)
    assert await serve.connect_mcp(s3) == {} and serve.mcp_offer({}) == ([], "", False)
    s4 = FakeSession(3, servers=[])
    assert await serve.connect_mcp(s4) == {}
    assert serve.SYSTEM.format(workdir="/app", mcp="").endswith("key results.")
    print("8 no/failed servers ok")
    # Finding 1b: a 400 with direct MCP tools -> switch to catalog mode and retry
    s9 = FakeSession(3)
    seen = []
    async def fake_create(**kw):
        names = [t["function"]["name"] for t in kw["tools"]]
        seen.append(names)
        if len(seen) == 1:
            raise Fake400("Error code: 400 - Invalid function declaration schema")
        msg = types.SimpleNamespace(content="done", tool_calls=None,
                                    model_dump=lambda **k: {"role": "assistant", "content": "done"})
        return types.SimpleNamespace(usage=None, choices=[types.SimpleNamespace(message=msg, finish_reason="stop")])
    serve.client.chat.completions.create = fake_create
    final = await serve.solve(s9)
    assert final == "done" and "apps__doc_read0" in seen[0] and "mcp_call" in seen[1] and "apps__doc_read0" not in seen[1], seen
    assert any("switching to mcp_find" in l for l in s9.logs)
    print("9 rejected declarations -> fallback ok")
    # Round 2, finding 1: a tool's own error mentioning HTTP 404 is not retried
    s10 = FakeSession(1)
    reg10 = await serve.connect_mcp(s10)
    s10.rpc_error_next_call = "downstream service returned HTTP 404"
    out10 = await serve.run_tool(s10, call("apps__doc_read0", path="x"), reg10)
    assert out10.startswith("error") and s10.inits == 1 and s10.calls == 1, (out10, s10.inits, s10.calls)
    # ...and a real 404 without a session ID is not retried either
    s11 = FakeSession(1); s11.stateless = True
    reg11 = await serve.connect_mcp(s11)
    s11.expire_next_call = True
    out11 = await serve.run_tool(s11, call("apps__doc_read0", path="x"), reg11)
    assert out11.startswith("error") and s11.inits == 1 and s11.calls == 1, (out11, s11.inits, s11.calls)
    print("10 404 retry only for a real session expiry ok")
    # Round 2, finding 2: no fallback once a direct MCP tool has been called
    s12 = FakeSession(3)
    seen12 = []
    async def create12(**kw):
        seen12.append([t["function"]["name"] for t in kw["tools"]])
        if len(seen12) == 1:
            tc = {"id": "c1", "type": "function", "function": {"name": "apps__doc_read0", "arguments": '{"path": "a"}'}}
            msg = types.SimpleNamespace(content=None, tool_calls=[tc],
                                        model_dump=lambda **k: {"role": "assistant", "tool_calls": [dict(tc, function=dict(tc["function"]))]})
            return types.SimpleNamespace(usage=None, choices=[types.SimpleNamespace(message=msg, finish_reason="tool_calls")])
        raise Fake400("Error code: 400 - something else")
    serve.client.chat.completions.create = create12
    try:
        await serve.solve(s12)
        raise AssertionError("expected the 400 to propagate")
    except openai.APIError:
        pass
    assert len(seen12) == 2 and seen12[1] == seen12[0], seen12
    assert not any("switching" in l for l in s12.logs), s12.logs
    print("11 no fallback after a direct MCP call ok")
    # Round 2, finding 3: NaN inside string-valued arguments is rejected
    r = await serve.run_tool(s2, call("mcp_call", tool="apps__doc_read7", arguments='{"x": NaN}'), reg2)
    assert r.startswith("error"), r
    print("12 non-finite numbers rejected ok")
    # Round 2, finding 4: a property named like a keyword is still simple
    named = {"type": "object", "properties": {"not": {"type": "string"},
             "additionalProperties": {"type": "boolean"}, "oneOf": {"type": "integer"}},
             "required": ["not"]}
    assert serve.simple_schema(named)
    assert serve.simple_schema({"type": "object", "properties": {"tags": {"type": "array", "items": {"type": "string"}}}})
    assert not serve.simple_schema({"type": "object", "properties": {"a": {"type": "array", "items": {"$ref": "#/x"}}}})
    assert not serve.simple_schema({"type": "object", "properties": {"a": {"anyOf": [{"oneOf": []}]}}})
    s13 = FakeSession(2, schema=named)
    assert serve.mcp_offer(await serve.connect_mcp(s13))[2] is True
    print("13 property names vs keywords ok")
    # Round 3, finding 1: a very deep schema goes to catalog mode, no crash
    deep = {"type": "string"}
    for _ in range(550):
        deep = {"type": "array", "items": deep}
    deep = {"type": "object", "properties": {"x": deep}}
    assert not serve.simple_schema(deep)
    s14 = FakeSession(2, schema=deep)
    t14, p14, d14 = serve.mcp_offer(await serve.connect_mcp(s14))
    assert not d14 and [t["function"]["name"] for t in t14] == ["mcp_find", "mcp_call"]
    shallow = {"type": "string"}
    for _ in range(10):
        shallow = {"type": "array", "items": shallow}
    assert serve.simple_schema({"type": "object", "properties": {"x": shallow}})
    print("14 deep schema -> catalog, no crash ok")
    # Round 3, finding 2: Draft 7 dependencies route to catalog mode
    dep = {"type": "object", "properties": {"a": {"type": "string"}},
           "dependencies": {"a": {"properties": {"b": {"$ref": "#/x"}}}}}
    assert not serve.simple_schema(dep)
    print("15 dependencies -> catalog ok")
    print("ALL TESTS PASSED")

asyncio.run(main())
