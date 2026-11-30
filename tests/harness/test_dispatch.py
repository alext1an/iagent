import json, time
from harness.dispatch import Tool, dispatch


def slow(args):
    time.sleep(3)
    return {"ok": True}


def boom(args):
    raise RuntimeError("db down")


REG = {
    "get_weather": Tool("get_weather", "...", {
        "type": "object",
        "properties": {"city": {"type": "string"},
                       "units": {"type": "string", "enum": ["celsius", "fahrenheit"]}},
        "required": ["city"], "additionalProperties": False},
        lambda a: {"city": a["city"], "temp": 12}),
    "add": Tool("add", "...", {
        "type": "object",
        "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
        "required": ["a", "b"]}, lambda a: {"sum": a["a"] + a["b"]}),
    "total": Tool("total", "...", {
        "type": "object",
        "properties": {"values": {"type": "array", "items": {"type": "number"}}},
        "required": ["values"]}, lambda a: {"total": sum(a["values"])}),
    "slow": Tool("slow", "...", {"type": "object", "properties": {}}, slow),
    "boom": Tool("boom", "...", {"type": "object", "properties": {}}, boom),
    "send_email": Tool("send_email", "...", {"type": "object", "properties": {}},
                       lambda a: {"sent": True}, consequential=True),
}


def test_dispatch_all_paths():
    calls = [
        {"id": "c1", "name": "get_weather", "arguments": {"city": "Tokyo"}},
        {"id": "c2", "name": "add", "arguments": {"a": True, "b": 2}},
        {"id": "c3", "name": "get_weather", "arguments": {"city": "Tokyo", "zip": "1"}},
        {"id": "c4", "name": "nope", "arguments": {}},
        {"id": "c5", "name": "slow", "arguments": {}},
        {"id": "c6", "name": "boom", "arguments": {}},
        {"id": "c7", "name": "send_email", "arguments": {}},
        {"id": "c8", "name": "add", "arguments": {"a": 1, "b": 2}},
        {"id": "c9"},  # 缺 name 和 arguments
    ]
    t0 = time.perf_counter()
    out = dispatch(calls, REG, confirm=lambda call: False, timeout_s=1.0)
    elapsed = time.perf_counter() - t0
    assert [r["id"] for r in out] == [c["id"] for c in calls]
    assert out[0]["is_error"] is False and json.loads(out[0]["content"])["temp"] == 12
    assert all(out[i]["is_error"] for i in (1, 2, 3, 4, 5, 6, 8))
    assert "RuntimeError" in out[5]["content"]
    assert json.loads(out[7]["content"])["sum"] == 3
    assert elapsed < 2.5


def test_array_validation():
    ok, bad, wrong_item = dispatch(
        [{"id": "a", "name": "total", "arguments": {"values": [1, 2]}},
         {"id": "b", "name": "total", "arguments": {"values": 5}},
         {"id": "c", "name": "total", "arguments": {"values": [1, "x"]}}],
        REG, confirm=lambda c: False)
    assert ok["is_error"] is False and bad["is_error"] and wrong_item["is_error"]
