#!/usr/bin/env python3
"""yaml_parse - Simple YAML parser for configuration files."""
import sys, re

def parse_yaml(text):
    lines = text.split("\n")
    return _parse_block(lines, 0, 0)[0]

def _parse_block(lines, idx, indent):
    result = None
    while idx < len(lines):
        line = lines[idx]
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        current_indent = len(line) - len(stripped)
        if current_indent < indent:
            break
        if current_indent > indent:
            break
        if stripped.startswith("- "):
            if result is None:
                result = []
            val_str = stripped[2:].strip()
            if ":" in val_str and not val_str.startswith('"'):
                sub, idx = _parse_block(lines, idx, current_indent + 2)
                # reparse as dict item within list
                key, val = val_str.split(":", 1)
                entry = {key.strip(): _parse_scalar(val.strip()) if val.strip() else None}
                if idx < len(lines):
                    nline = lines[idx].lstrip() if idx < len(lines) else ""
                    nindent = len(lines[idx]) - len(lines[idx].lstrip()) if idx < len(lines) else 0
                    if nindent > current_indent + 2:
                        sub_val, idx = _parse_block(lines, idx, nindent)
                        entry[key.strip()] = sub_val
                    elif not val.strip():
                        sub_val, idx = _parse_block(lines, idx, current_indent + 2 + 2)
                        if sub_val is not None:
                            entry[key.strip()] = sub_val
                result.append(entry)
            else:
                result.append(_parse_scalar(val_str))
                idx += 1
        elif ":" in stripped:
            if result is None:
                result = {}
            key, val = stripped.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val:
                result[key] = _parse_scalar(val)
                idx += 1
            else:
                idx += 1
                if idx < len(lines):
                    next_line = lines[idx]
                    next_stripped = next_line.lstrip()
                    next_indent = len(next_line) - len(next_stripped)
                    if next_indent > current_indent:
                        sub, idx = _parse_block(lines, idx, next_indent)
                        result[key] = sub
                    else:
                        result[key] = None
                else:
                    result[key] = None
        else:
            idx += 1
    return result, idx

def _parse_scalar(val):
    if not val:
        return None
    if val.startswith('"') and val.endswith('"'):
        return val[1:-1]
    if val.startswith("'") and val.endswith("'"):
        return val[1:-1]
    if val.lower() == "true": return True
    if val.lower() == "false": return False
    if val.lower() == "null" or val == "~": return None
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1]
        if not inner.strip(): return []
        return [_parse_scalar(x.strip()) for x in inner.split(",")]
    try: return int(val)
    except ValueError:
        try: return float(val)
        except ValueError: return val

def test():
    yaml = """
name: myapp
version: 1
debug: true
database:
  host: localhost
  port: 5432
tags:
  - web
  - api
  - prod
"""
    d = parse_yaml(yaml)
    assert d["name"] == "myapp"
    assert d["version"] == 1
    assert d["debug"] == True
    assert d["database"]["host"] == "localhost"
    assert d["database"]["port"] == 5432
    assert d["tags"] == ["web", "api", "prod"]
    simple = "key: value"
    assert parse_yaml(simple) == {"key": "value"}
    inline = 'items: [1, 2, 3]'
    d2 = parse_yaml(inline)
    assert d2["items"] == [1, 2, 3]
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("yaml_parse: YAML parser. Use --test")
