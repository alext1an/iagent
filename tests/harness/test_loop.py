from harness.dispatch import Tool
from harness.loop import run_agent


class FakeModel:
    """Test dummy model"""

    def __init__(self, script):
        self.script = list(script)
        self.seen = []

    def __call__(self, messages):
        self.seen.append([dict(m) for m in messages])
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


REG = {
    "get_weather": Tool("get_weather", "...", {
        "type": "object", "properties": {"city": {"type": "string"}},
        "required": ["city"], "additionalProperties": False},
        lambda a: {"city": a["city"], "temp": 12}),
    "add": Tool("add", "...", {
        "type": "object",
        "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
        "required": ["a", "b"]}, lambda a: {"sum": a["a"] + a["b"]}),
}
W = lambda i, city: {"id": f"w{i}", "name": "get_weather", "arguments": {"city": city}}


def unanswered(messages):
    asked = [c["id"] for m in messages if m["role"] == "assistant" for c in m.get("tool_calls") or []]
    answered = {m["tool_call_id"] for m in messages if m["role"] == "tool"}
    return [i for i in asked if i not in answered]


def test_done_with_error_recovery():
    m = FakeModel([
        {"content": None, "tool_calls": [W(1, "Tokyo"), W(2, "Zurich")]},
        {"content": None, "tool_calls": [{"id": "a1", "name": "add", "arguments": {"a": "12"}}]},
        {"content": None, "tool_calls": [{"id": "a2", "name": "add", "arguments": {"a": 12, "b": 12}}]},
        {"content": "Both are 12C; sum is 24.", "tool_calls": []},
    ])
    r = run_agent(m, "weather?", REG)
    assert r["status"] == "done" and r["answer"].startswith("Both") and r["steps"] == 4
    assert [t["tool_call_id"] for t in r["messages"] if t["role"] == "tool"] == ["w1", "w2", "a1", "a2"]
    assert m.seen[2][-1]["is_error"] is True
    assert m.seen[1][-1]["tool_call_id"] == "w2"


def test_loop_detection_closes_calls():
    m = FakeModel([{"content": None, "tool_calls": [W(i, "Tokyo")]} for i in range(10)])
    r = run_agent(m, "x", REG)
    assert r["status"] == "loop" and r["steps"] == 3
    assert unanswered(r["messages"]) == []


def test_max_steps():
    m = FakeModel([{"content": None, "tool_calls": [W(i, f"c{i}")]} for i in range(10)])
    r = run_agent(m, "x", REG, max_steps=4)
    assert r["status"] == "max_steps" and r["steps"] == 4


def test_tool_budget_closes_calls():
    m = FakeModel([
        {"content": None, "tool_calls": [W(3 * i + j, f"c{3 * i + j}") for j in range(3)]}
        for i in range(5)
    ])
    r = run_agent(m, "x", REG, max_tool_calls=5)
    assert r["status"] == "tool_budget"
    tool_msgs = [x for x in r["messages"] if x["role"] == "tool"]
    assert len([t for t in tool_msgs if not t["is_error"]]) == 3
    assert unanswered(r["messages"]) == []


def test_model_error():
    r = run_agent(FakeModel([RuntimeError("503 from provider")]), "x", REG)
    assert r["status"] == "model_error" and r["steps"] == 1
