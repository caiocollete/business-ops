from __future__ import annotations

import ast
from pathlib import Path
from typing import Any


def load_yaml_like(path: str | Path) -> dict[str, Any]:
    raw = Path(path).read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        loaded = yaml.safe_load(raw)
        return loaded or {}
    except Exception:
        return _parse_yaml_subset(raw)


def _parse_yaml_subset(raw: str) -> dict[str, Any]:
    lines = []
    for original_line in raw.splitlines():
        if not original_line.strip():
            continue
        if original_line.lstrip().startswith("#"):
            continue
        indent = len(original_line) - len(original_line.lstrip(" "))
        lines.append((indent, original_line.strip()))
    parsed, _ = _parse_block(lines, 0, 0)
    return parsed if isinstance(parsed, dict) else {}


def _parse_block(lines: list[tuple[int, str]], index: int, indent: int) -> tuple[Any, int]:
    items: list[Any] = []
    mapping: dict[str, Any] = {}
    mode: str | None = None

    while index < len(lines):
      current_indent, text = lines[index]
      if current_indent < indent:
          break
      if current_indent > indent:
          raise ValueError(f"Invalid indentation near: {text}")

      if text.startswith("- "):
          if mode in (None, "list"):
              mode = "list"
          else:
              raise ValueError("Mixed list and mapping on same level")
          payload = text[2:].strip()
          if ": " in payload:
              key, value = payload.split(": ", 1)
              node: dict[str, Any] = {key: _parse_scalar(value)}
              index += 1
              if index < len(lines) and lines[index][0] > indent:
                  child, index = _parse_block(lines, index, indent + 2)
                  if isinstance(child, dict):
                      node.update(child)
                  elif child not in ({}, []):
                      node["items"] = child
              items.append(node)
              continue
          if payload.endswith(":"):
              key = payload[:-1]
              index += 1
              child, index = _parse_block(lines, index, indent + 2)
              items.append({key: child})
              continue
          items.append(_parse_scalar(payload))
          index += 1
          continue

      if mode in (None, "map"):
          mode = "map"
      else:
          raise ValueError("Mixed mapping and list on same level")

      if text.endswith(":"):
          key = text[:-1]
          index += 1
          if index < len(lines) and lines[index][0] > indent:
              child, index = _parse_block(lines, index, indent + 2)
              mapping[key] = child
          else:
              mapping[key] = {}
          continue

      key, value = text.split(":", 1)
      mapping[key.strip()] = _parse_scalar(value.strip())
      index += 1

    if mode == "list":
        return items, index
    return mapping, index


def _parse_scalar(value: str) -> Any:
    if value in ("true", "True"):
        return True
    if value in ("false", "False"):
        return False
    if value in ("null", "None", "~", ""):
        return None if value != "" else ""
    try:
        return ast.literal_eval(value)
    except Exception:
        pass
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value
