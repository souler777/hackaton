"""The app's OpenAPI must cover docs/openapi.yaml: every path/method, success code, response fields,
required fields and enum values; requests must not require more than the contract."""

from pathlib import Path

import pytest
import yaml

from app.main import create_app

CONTRACT_PATH = Path(__file__).resolve().parents[2] / "docs" / "openapi.yaml"
PREFIX = "/api/v1"
# Deliberate strictness beyond the contract: an upload without a file is meaningless.
EXTRA_REQUIRED_OK = {("POST", "/tasks/upload"): {"file"}}


@pytest.fixture(scope="module")
def specs():
    if not CONTRACT_PATH.exists():
        pytest.skip("docs/openapi.yaml not found")
    contract = yaml.safe_load(CONTRACT_PATH.read_text(encoding="utf-8"))
    return contract, create_app().openapi()


def resolve(spec: dict, node: dict | None) -> dict:
    """Follow $ref and unwrap allOf/anyOf (nullable wrappers) down to a concrete schema."""
    seen = 0
    while node and seen < 10:
        seen += 1
        if "$ref" in node:
            name = node["$ref"].split("/")[-1]
            node = spec["components"]["schemas"][name]
            continue
        for combo in ("allOf", "anyOf", "oneOf"):
            if combo in node:
                parts = [resolve(spec, p) for p in node[combo] if p.get("type") != "null"]
                if len(parts) == 1:
                    node = parts[0]
                    break
                merged: dict = {"type": "object", "properties": {}, "required": []}
                for p in parts:
                    merged["properties"].update(p.get("properties", {}))
                    merged["required"] += p.get("required", [])
                node = merged
                break
        else:
            return node
    return node or {}


def enum_of(spec: dict, prop: dict) -> set | None:
    r = resolve(spec, prop)
    if "enum" in r:
        return set(r["enum"])
    if r.get("type") == "array":
        return enum_of(spec, r.get("items", {}))
    return None


def body_schema(spec: dict, op: dict, code: str | None = None) -> dict:
    holder = op["responses"].get(code, {}) if code else op.get("requestBody", {})
    content = holder.get("content", {})
    media = content.get("application/json") or content.get("multipart/form-data") or {}
    return resolve(spec, media.get("schema"))


def operations(contract: dict):
    for path, methods in contract["paths"].items():
        for method, op in methods.items():
            yield path, method, op


def test_every_contract_operation_exists(specs):
    contract, app = specs
    missing = [
        f"{method.upper()} {path}"
        for path, method, _ in operations(contract)
        if method not in app["paths"].get(PREFIX + path, {})
    ]
    assert not missing, f"not implemented: {missing}"


def test_success_codes_match(specs):
    contract, app = specs
    wrong = []
    for path, method, op in operations(contract):
        expected = next(c for c in op["responses"] if c.startswith("2"))
        actual = app["paths"][PREFIX + path][method]["responses"]
        if expected not in actual:
            wrong.append(f"{method.upper()} {path}: want {expected}, have {sorted(actual)}")
    assert not wrong, wrong


def test_response_fields_match(specs):
    contract, app = specs
    problems = []
    for path, method, op in operations(contract):
        code = next(c for c in op["responses"] if c.startswith("2"))
        want = body_schema(contract, op, code)
        have = body_schema(app, app["paths"][PREFIX + path][method], code)
        if want.get("type") == "array":
            want, have = resolve(contract, want.get("items")), resolve(app, have.get("items"))
        props = want.get("properties", {})
        if not props:
            continue
        have_props = have.get("properties", {})
        for name, prop in props.items():
            if name not in have_props:
                problems.append(f"{method.upper()} {path}: response lacks '{name}'")
                continue
            want_enum, have_enum = enum_of(contract, prop), enum_of(app, have_props[name])
            if want_enum and want_enum != have_enum:
                problems.append(f"{method.upper()} {path}: '{name}' enum {have_enum} != {want_enum}")
        for name in want.get("required", []):
            if name not in have.get("required", []):
                problems.append(f"{method.upper()} {path}: '{name}' must be required in response")
    assert not problems, "\n".join(problems)


def test_requests_accept_contract_fields(specs):
    contract, app = specs
    problems = []
    for path, method, op in operations(contract):
        want = body_schema(contract, op)
        if not want.get("properties"):
            continue
        have = body_schema(app, app["paths"][PREFIX + path][method])
        have_props = have.get("properties", {})
        for name, prop in want["properties"].items():
            if name not in have_props:
                problems.append(f"{method.upper()} {path}: request ignores '{name}'")
                continue
            want_enum, have_enum = enum_of(contract, prop), enum_of(app, have_props[name])
            if want_enum and want_enum != have_enum:
                problems.append(f"{method.upper()} {path}: '{name}' enum {have_enum} != {want_enum}")
        extra_required = set(have.get("required", [])) - set(want.get("required", []))
        extra_required -= EXTRA_REQUIRED_OK.get((method.upper(), path), set())
        if extra_required:
            problems.append(f"{method.upper()} {path}: requires more than the contract: {sorted(extra_required)}")
    assert not problems, "\n".join(problems)
