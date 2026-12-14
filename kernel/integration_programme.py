"""Validate the planning graph and compare *untrusted* integration evidence.

Never authenticates attestations, adopts a programme, completes tasks or grants
deployment authority. The operator owns the expected request set.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "policy/integration"
LANES = {"lean": "lean", "quint": "quint", "correspondence": "runtime", "review": "review"}
ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,127}\Z")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
SCOPE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
HEX = {n: re.compile(rf"[0-9a-f]{{{n}}}\Z") for n in (40, 64)}
INPUTS = {"programme": "programme.json", "evidence_protocol": "evidence-protocol.md"}
REQUEST_KEYS = "schema programme_sha256 task check lane scope definition_sha256 sources inputs policy_sha256 environment_sha256 attempt checker"
RECEIPT_KEYS = "schema request result artifacts attestation_sha256"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def fields(value, names):
    require(isinstance(value, dict) and set(value) == set(names.split()), f"expected fields: {names}")


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def digest(value, size=64):
    require(matches(HEX[size], value), "invalid digest")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def strict_json(raw):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, "duplicate JSON key")
            result[k] = v
        return result
    def reject_constant(value):
        raise ValueError(f"invalid JSON constant {value}")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)


def text(value, limit=2000):
    require(isinstance(value, str) and 0 < len(value.encode("utf-8")) <= limit and value.strip(), "invalid text")


def ids(value, known=None, maximum=32, nonempty=False):
    require(isinstance(value, list) and (not nonempty or bool(value)) and len(value) <= maximum,
            "invalid identifier list")
    require(all(matches(ID, x) for x in value) and len(set(value)) == len(value), "invalid/duplicate identifier")
    if known is not None:
        require(set(value) <= known, "unknown dependency")


def indexed(rows, maximum=64):
    require(isinstance(rows, list) and 0 < len(rows) <= maximum, "invalid row count")
    require(all(isinstance(row, dict) for row in rows), "invalid row")
    keys = [row.get("id") for row in rows]
    ids(keys, maximum=maximum, nonempty=True)
    return {row["id"]: row for row in rows}


def order(graph):
    """Deterministic predecessor-first traversal, refusing cycles/dangling edges."""
    left = {key: set(deps) for key, deps in graph.items()}
    require(all(deps <= left.keys() for deps in left.values()), "unknown dependency")
    result = []
    while left:
        ready = sorted(k for k, deps in left.items() if not deps)
        require(bool(ready), "cyclic dependency")
        result.extend(ready)
        for key in ready:
            del left[key]
        for deps in left.values():
            deps.difference_update(ready)
    return result


def validate_programme(doc):
    fields(doc, "schema programme version status components interfaces tasks")
    require(doc["schema"] == "estate.integration-programme.v1" and
            doc["programme"] == "estate-integration" and doc["version"] == "1.0.0"
            and doc["status"] == "planned", "unknown programme or nonplanning status")
    components = indexed(doc["components"])
    for row in components.values():
        fields(row, "id repository boundary requires")
        require(matches(REPO, row["repository"]) or row["repository"] in
                ("external:git-forge", "external:infrastructure", "external:communications"),
                "invalid repository")
        text(row["boundary"])
        ids(row["requires"], components.keys())
    order({key: row["requires"] for key, row in components.items()})
    require(isinstance(doc["interfaces"], list) and 0 < len(doc["interfaces"]) <= 256,
            "invalid interfaces")
    edges = set()
    for edge in doc["interfaces"]:
        fields(edge, "producer consumer contract status")
        text(edge["contract"])
        pair = (edge["producer"], edge["consumer"])
        require(all(matches(ID, ident) and ident in components for ident in pair)
                and pair[0] != pair[1] and pair not in edges and edge["status"] == "target",
                "invalid/repeated interface or unsupported status")
        edges.add(pair)
    tasks = indexed(doc["tasks"])
    covered = set()
    for row in tasks.values():
        fields(row, "id title owners depends_on objective status checks")
        require(row["status"] == "planned", "task status not planning-only")
        text(row["title"], 300)
        text(row["objective"])
        ids(row["owners"], components.keys(), nonempty=True)
        covered.update(row["owners"])
        ids(row["depends_on"], tasks.keys())
        checks = indexed(row["checks"], 32)
        require(set(checks) == LANES.keys(), "missing or unknown required check")
        for check in checks.values():
            fields(check, "id lane claim")
            require(check["lane"] == LANES[check["id"]], "wrong check lane")
            text(check["claim"])
    require(covered == components.keys(), "unassigned component")
    order({key: row["depends_on"] for key, row in tasks.items()})
    return tasks


def generate_blueprint(doc, directory=ROOT):
    tasks = validate_programme(doc)
    input_digests = {name: sha(directory / path) for name, path in INPUTS.items()}
    return {
        "schema_version": 2,
        "project": {"key": doc["programme"], "name": "Estate integration"},
        "roadmaps": [{"key": "master", "name": "Master integration programme", "workflows": [{
            "id": "integration-v1", "name": "Integration through independent acceptance",
            "readiness_contract": {"schema_version": 1, "sop_digest": sha(directory / "SOP.md"),
                "sop_version": doc["version"], "input_digests": input_digests,
                "manifest_input": "workflow_manifest"},
            "tasks": [{"id": k, "title": tasks[k]["title"], "description": tasks[k]["objective"],
                "definition_of_done": [{"id": c["id"], "description": c["claim"]} for c in tasks[k]["checks"]],
                "depends_on": tasks[k]["depends_on"],
                "artifact_requirements": sorted([*input_digests, "workflow_manifest"])}
                for k in order({k: t["depends_on"] for k, t in tasks.items()})]
        }]}]
    }


def validate_request(request, doc, programme_sha256):
    tasks = validate_programme(doc)
    fields(request, REQUEST_KEYS)
    require(request["schema"] == "estate.integration-request.v1", "wrong request schema")
    require(request["programme_sha256"] == programme_sha256, "stale programme")
    for field in ("programme_sha256", "definition_sha256", "policy_sha256", "environment_sha256"):
        digest(request[field])
    require(matches(ID, request["task"]) and request["task"] in tasks, "unknown task")
    require(matches(ID, request["check"]) and LANES.get(request["check"]) == request["lane"], "wrong lane")
    fields(request["scope"], "chapter tenant project run task_instance")
    require(all(matches(SCOPE_ID, v) for v in request["scope"].values()), "invalid scope")
    require(all(matches(SCOPE_ID, request[k]) for k in ("attempt", "checker")), "invalid attempt/checker")
    sources = request["sources"]
    require(isinstance(sources, list) and 0 < len(sources) <= 64, "invalid source list")
    for s in sources:
        fields(s, "repository commit tree")
        require(matches(REPO, s["repository"]), "invalid source repository")
        digest(s["commit"], 40)
        digest(s["tree"], 40)
    repos = [s["repository"] for s in sources]
    require(repos == sorted(set(repos)), "duplicate or unsorted sources")
    components = {c["id"]: c["repository"] for c in doc["components"]}
    owned = {components[o] for o in tasks[request["task"]]["owners"] if not components[o].startswith("external:")}
    require(owned <= set(repos), "missing owner source")
    inputs = request["inputs"]
    require(isinstance(inputs, dict) and set(inputs) == set(tasks[request["task"]]["depends_on"]),
            "missing or unexpected predecessor receipt")
    for value in inputs.values():
        digest(value)


def assess(doc, programme_sha256, expected, receipts):
    """Structural completeness only; invalid/incomplete input returns HOLD."""
    try:
        require(isinstance(expected, list) and len(expected) == len(LANES), "incomplete request set")
        require(isinstance(receipts, list) and len(receipts) <= len(LANES), "invalid receipt set")
        for r in expected:
            validate_request(r, doc, programme_sha256)
        obligations = {r["check"]: r for r in expected}
        require(set(obligations) == LANES.keys(), "missing/repeated required request")
        # One exact task/scope/definition/source/dependency/policy binding.
        keys = set(REQUEST_KEYS.split()) - {"check", "lane", "checker", "environment_sha256", "attempt"}
        first = {k: expected[0][k] for k in keys}
        require(all({k: r[k] for k in keys} == first for r in expected), "mixed task binding")
        seen = {}
        for receipt in receipts:
            fields(receipt, RECEIPT_KEYS)
            require(receipt["schema"] == "estate.integration-receipt.v1", "wrong receipt schema")
            validate_request(receipt["request"], doc, programme_sha256)
            check = receipt["request"]["check"]
            require(check not in seen and receipt["request"] == obligations[check],
                    "duplicate or substituted request")
            require(receipt["result"] in ("passed", "failed", "error", "cancelled", "inconclusive"),
                    "unknown result")
            artifacts = receipt["artifacts"]
            require(isinstance(artifacts, list) and 0 < len(artifacts) <= 64, "missing artifacts")
            for value in artifacts:
                digest(value)
            require(len(set(artifacts)) == len(artifacts), "duplicate artifact")
            digest(receipt["attestation_sha256"])
            seen[check] = receipt["result"]
        require(set(seen) == LANES.keys(), "missing checks")
        require(all(v == "passed" for v in seen.values()), "nonpassing check")
        return {"status": "candidate-complete-unverified", "authority": False}
    except (ValueError, TypeError, KeyError) as error:
        return {"status": "hold", "authority": False, "reason": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-blueprint", action="store_true")
    args = parser.parse_args()
    programme = strict_json((ROOT / "programme.json").read_bytes())
    rendered = json.dumps(generate_blueprint(programme), indent=2, ensure_ascii=False) + "\n"
    path = ROOT / "blueprint.json"
    if args.write_blueprint:
        path.write_text(rendered, encoding="utf-8")
    require(path.read_text(encoding="utf-8") == rendered, "stale generated blueprint")
    print(f"Planning graph valid: {len(programme['components'])} components, {len(programme['interfaces'])} target interfaces, {len(programme['tasks'])} milestones; no adoption or acceptance.")


if __name__ == "__main__":
    main()
