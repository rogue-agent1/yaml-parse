#!/usr/bin/env python3
"""yaml_parse - Minimal YAML parser for simple configs (no anchors/aliases)."""
import sys, re

def parse(text):
    lines = text.splitlines()
    return _parse_block(lines, 0, 0)[0]

def _parse_block(lines, start, indent):
    result = {}
    is_list = False
    lst = []
    i = start
    while i < len(lines):
        line = lines[i]
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            i += 1; continue
        cur_indent = len(line) - len(stripped)
        if cur_indent < indent: break
        if cur_indent > indent:
            i += 1; continue
        if stripped.startswith("- "):
            is_list = True
            lst.append(_parse_scalar(stripped[2:].strip()))
            i += 1
        elif ":" in stripped:
            key, val = stripped.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val:
                result[key] = _parse_scalar(val)
            else:
                # Nested block
                child, ni = _parse_block(lines, i + 1, cur_indent + 2)
                result[key] = child
                i = ni
                continue
            i += 1
        else:
            i += 1
    if is_list: return lst, i
    return result, i

def _parse_scalar(val):
    if val.startswith('"') and val.endswith('"'): return val[1:-1]
    if val.startswith("'") and val.endswith("'"): return val[1:-1]
    if val == "true" or val == "True": return True
    if val == "false" or val == "False": return False
    if val == "null" or val == "~": return None
    if val.startswith("["):
        inner = val[1:-1]
        if not inner.strip(): return []
        return [_parse_scalar(v.strip()) for v in inner.split(",")]
    try: return int(val)
    except ValueError:
        try: return float(val)
        except ValueError: return val

def test():
    text = """
name: myapp
version: 2
debug: true
database:
  host: localhost
  port: 5432
tags: [web, api]
"""
    cfg = parse(text)
    assert cfg["name"] == "myapp"
    assert cfg["version"] == 2
    assert cfg["debug"] is True
    assert cfg["database"]["host"] == "localhost"
    assert cfg["database"]["port"] == 5432
    assert cfg["tags"] == ["web", "api"]
    print("yaml_parse: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: yaml_parse.py --test")
