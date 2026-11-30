import json
import time
import concurrent
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutTimeout
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict
    executor: Callable[[dict], Any]
    consequential: bool = False


def validate(schema: dict, value: Any) -> list[str]:
    """
    validate the value against the schema
    return a list of errors
    """
    errors = []
    t = schema.get("type")
    if t == "object":
        if not isinstance(value, dict):
            return [f"expected object, got {type(value).__name__}"]
        for field in schema.get("required", []):
            if field not in value:
                errors.append(f"missing required field '{field}'")
        properties = schema.get("properties", {})
        for key, item in value.items():
            if key in properties:
                errors.extend(validate(properties[key], item))
            elif "additionalProperties" in schema and schema["additionalProperties"] is False:
                errors.append(f"additional property '{key}' not in schema")
    if t == "number" and (isinstance(value, bool) or not isinstance(value, (int, float))):
        errors.append(f"expected number, got {type(value).__name__}")
    if t == "string" and not isinstance(value, str):
        errors.append(f"expected string, got {type(value).__name__}")
    if t == "boolean" and not isinstance(value, bool):
        errors.append(f"expected boolean, got {type(value).__name__}")
    if t == "array":
        if not isinstance(value, list):
            errors.append(f"expected array, got {type(value).__name__}")
        elif "items" in schema:
            for item in value:
                errors.extend(validate(schema["items"], item))
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"value {value!r} not in enum {schema['enum']}")

    return errors


def dispatch(
    calls: list[dict],
    registry: dict[str, Tool],
    confirm: Callable[[dict], bool],
    timeout_s: float = 2.0,
) -> list[dict]:
    """calls: [{"id":..., "name":..., "arguments": {...}}, ...]
    return: {"id": ..., "content": str, "is_error": bool}
    """

    results: list[dict | None] = [None] * len(calls)
    pending: list[dict] = []
    for i, call in enumerate(calls):
        name = call.get("name")
        arguments = call.get("arguments")
        missing = [field for field in ("id", "name", "arguments") if field not in call]
        if missing:
            results[i] = {
                "id": call.get("id"),
                "content": "missing required field(s): " + ", ".join(f"'{field}'" for field in missing),
                "is_error": True,
            }
            continue
        tool = registry.get(name)
        if tool is None:
            results[i] = {
                "id": call["id"],
                "content":
                f"unknown tool '{name}', available tools: {list(registry.keys())}",
                "is_error": True
            }
            continue
        val_errors = validate(tool.input_schema, arguments)
        if val_errors:
            results[i] = {
                "id": call["id"],
                "content":
                f"invalid arguments for tool '{name}': {val_errors}",
                "is_error": True
            }
            continue
        if tool.consequential and not confirm(call):
            results[i] = {
                "id": call["id"],
                "content":
                f"user declined to execute consequential tool '{name}'",
                "is_error": True
            }
            continue
        pending.append((i, call, tool))
    if pending:
        executor = ThreadPoolExecutor(max_workers=len(pending))
        futures = {
            executor.submit(tool.executor, call["arguments"]): i
            for i, call, tool in pending
        }
        try:
            done, not_done = concurrent.futures.wait(futures, timeout=timeout_s)
            for future in done:
                i = futures[future]
                try:
                    result = future.result()
                    results[i] = {
                        "id": calls[i]["id"],
                        "content": json.dumps(result),
                        "is_error": False,
                    }
                except Exception as e:
                    results[i] = {
                        "id": calls[i]["id"],
                        "content": f"tool '{calls[i]['name']}' raised {type(e).__name__}: {e}",
                        "is_error": True,
                    }
            for future in not_done:
                i = futures[future]
                results[i] = {
                    "id": calls[i]["id"],
                    "content": f"tool '{calls[i]['name']}' timed out",
                    "is_error": True,
                }
        finally:
            executor.shutdown(wait=False, cancel_futures=True)
    return results