import json
from harness.dispatch import dispatch

def run_agent(
    model,
    user_msg: str,
    registry: dict,
    max_steps: int = 6,
    max_tool_calls: int = 10,
    repeat_limit: int = 3,
) -> dict:
    """
    run agent
    """
    messages = [{"role": "user", "content": user_msg}]
    executed = 0
    steps = 0
    status = "max_steps"
    answer = None
    error = None
    streaks: dict[tuple[str, str], int] = {}

    def reject(calls, reason: str) -> None:
        for call in calls:
            messages.append({
                "role": "tool",
                "tool_call_id": call.get("id"),
                "content": reason,
                "is_error": True,
            })

    while steps < max_steps:
        steps += 1
        try:
            response = model(messages)
        except Exception as e:
            status = "model_error"
            error = f"{type(e).__name__}: {e}"
            break

        calls = response.get("tool_calls") or []
        messages.append({
            "role": "assistant",
            "content": response.get("content"),
            "tool_calls": calls,
        })
        if not calls:
            status = "done"
            answer = response.get("content")
            break

        counts: dict[tuple[str, str], int] = {}
        for call in calls:
            key = (call.get("name"), json.dumps(call.get("arguments"), sort_keys=True))
            counts[key] = counts.get(key, 0) + 1
        for key in list(streaks):
            if key not in counts:
                del streaks[key]
        looped = False
        for key, n in counts.items():
            streaks[key] = streaks.get(key, 0) + n
            if streaks[key] >= repeat_limit:
                looped = True
        if looped:
            status = "loop"
            reject(calls, "not executed: repeated tool call")
            break

        if executed + len(calls) > max_tool_calls:
            status = "tool_budget"
            reject(calls, "not executed: tool budget exceeded")
            break

        executed += len(calls)
        results = dispatch(calls, registry, lambda _call: False)
        for result in results:
            messages.append({
                "role": "tool",
                "tool_call_id": result["id"],
                "content": result["content"],
                "is_error": result["is_error"],
            })

    return {
        "status": status,
        "answer": answer,
        "error": error,
        "steps": steps,
        "messages": messages,
    }