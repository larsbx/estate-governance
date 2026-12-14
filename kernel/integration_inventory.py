"""Read-only source inventory for the master programme (never an admission gate).

Validate a reviewed snapshot against the programme, replay public Git objects,
and classify current ref observations. Private and external evidence is HOLD;
absence of a manifest at an observed commit is not absence of authority.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from integration_programme import fields, require, digest, text, order, strict_json, validate_programme

ROOT = Path(__file__).resolve().parents[1]
PROGRAMME = ROOT / "policy/integration/programme.json"
INVENTORY = ROOT / "policy/integration/inventory/snapshot.json"
VECTORS = ROOT / "formal/lean/InventoryVectors.lean"

# Explicit public disclosure allowlist, based on reviewed repository visibility.
# No private object identity, path, file bytes, secrets or host topology is retained.
PUBLIC = {
    "larsbx/estate-governance", "larsbx/biz-kit", "larsbx/spruce-goose", "larsbx/the-bridge",
}
ANCHORS = {
    "estate_governance": ["ESTATE.toml", "policy/integration/programme.json", "kernel/integration_programme.py",
                          "formal/lean/lean-toolchain", "formal/quint/package-lock.json", "policy/estate-registry.toml"],
    "keel": ["apps/keel/README.md", "apps/keel/lib/keel/decision.ex", "apps/keel/mix.exs"],
    "task_core": ["apps/task_core/README.md", "apps/task_core/lib/task_core/blueprint/readiness_contract.ex",
                  "apps/task_core/priv/estate_integration/source-pin.json", "apps/task_core/mix.exs",
                  "mix.exs", "mix.lock", ".tool-versions"],
    "coop_substrate": ["apps/coop_substrate/README.md", "apps/coop_substrate/lib/coop_substrate/agent_launch_admission.ex",
                       "apps/coop_substrate/lib/coop_substrate/artifact_custody.ex", "apps/coop_substrate/mix.exs"],
    "agent_core": ["apps/agent_core/README.md", "apps/agent_core/lib/agent_core/profiles.ex",
                   "apps/agent_core/lib/agent_core/attempts.ex", "apps/agent_core/mix.exs"],
    "agent_ops_store": ["apps/agent_ops_store/lib/agent_ops_store/coordinator.ex",
                        "apps/agent_ops_store/lib/agent_ops_store/event_replay.ex", "apps/agent_ops_store/mix.exs"],
    "proof_bank": ["apps/proof_bank_core/README.md", "apps/proof_bank_core/lib/proof_bank_core.ex",
                   "apps/proof_bank_core/mix.exs"],
    "legacy_spruce": ["apps/spruce_goose/README.md", "apps/spruce_goose/mix.exs",
                      "apps/coop_substrate/lib/coop_substrate/legacy_parity.ex"],
    "spruce_worker": ["README.md", "spec/supervisor.qnt", "src/core.goose", "src/shell.goose", "src/wire.goose",
                      "Makefile", "spec/package-lock.json", "spec/quint-tools.json", "spec/apalache-pin.json"],
    "bridge": ["README.md", "frontend/src/lib/server/ship.js", "lib/bridge/web/router.ex", "mix.lock",
               "mix.exs", "frontend/package-lock.json"],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(path, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(path), *args],
                                   stderr=subprocess.PIPE, timeout=90)


def object_entry(repo, commit, path):
    rows = git(repo, "ls-tree", "-z", commit, "--", path).split(b"\0")
    nonempty = [r for r in rows if r]
    if not nonempty:
        return None
    require(len(nonempty) == 1, "ambiguous Git object")
    metadata, found = nonempty[0].split(b"\t", 1)
    mode, kind, oid = metadata.decode("ascii").split()
    require(found.decode("utf-8") == path and mode in ("100644", "100755") and kind == "blob",
            "not a regular tracked blob")
    return {"blob": oid, "sha256": sha(git(repo, "cat-file", "blob", oid))}


def graph_certificate(doc, key, dep):
    graph = {x["id"]: x[dep] for x in doc[key]}
    ordered = order(graph)
    rank = {x: i for i, x in enumerate(ordered)}
    return {"order": ordered, "edges": sorted([[rank[p], rank[c]] for c, ps in graph.items() for p in ps])}


def classify(snapshot, current):
    """Classify independently supplied ref observations, never accept them as grants."""
    return {repo: ("hold-restricted" if row["status"] == "restricted" else
                   "hold-unobserved" if current.get(repo) is None else
                   "hold-drift" if current[repo] != row["commit"] else "ref-matches-snapshot")
            for repo, row in snapshot["repositories"].items()}


def validate(snapshot, programme_bytes):
    programme = strict_json(programme_bytes)
    validate_programme(programme)
    fields(snapshot, "schema programme_sha256 repositories components interfaces ranks")
    require(snapshot["schema"] == "estate.integration-inventory.v1"
            and snapshot["programme_sha256"] == sha(programme_bytes), "wrong programme binding")
    components = {c["id"]: c for c in programme["components"]}
    repos = {c["repository"] for c in components.values() if not c["repository"].startswith("external:")}
    require(isinstance(snapshot["repositories"], dict) and set(snapshot["repositories"]) == repos,
            "repository coverage mismatch")
    for repo, row in snapshot["repositories"].items():
        if repo not in PUBLIC:
            fields(row, "status")
            require(row["status"] == "restricted", "restricted source disclosure forbidden")
            continue
        fields(row, "status commit tree root_manifest blobs")
        require(row["status"] == "public-source-observed", "invalid source state")
        digest(row["commit"], 40)
        digest(row["tree"], 40)
        require(row["root_manifest"] in ("present", "absent"), "unknown manifest state")
        expected = {p for c in components.values() if c["repository"] == repo for p in ANCHORS[c["id"]]}
        require(set(row["blobs"]) == expected, "anchor coverage mismatch")
        require(("ESTATE.toml" in expected) == (row["root_manifest"] == "present"), "root manifest contradiction")
        for obj in row["blobs"].values():
            fields(obj, "blob sha256")
            digest(obj["blob"], 40)
            digest(obj["sha256"])
    require(isinstance(snapshot["components"], dict) and set(snapshot["components"]) == set(components),
            "component coverage mismatch")
    for key, row in snapshot["components"].items():
        fields(row, "source_scope deployment authority observation")
        repo = components[key]["repository"]
        expected = ("public-source-observed" if repo in PUBLIC else
                    "external-hold" if repo.startswith("external:") else "restricted-hold")
        require(row["source_scope"] == expected and row["deployment"] == "hold-unobserved"
                and row["authority"] == "not-admitted", "unsupported component promotion")
        text(row["observation"])
    expected_interfaces = [{"producer": x["producer"], "consumer": x["consumer"],
                            "status": "target-unverified"} for x in programme["interfaces"]]
    require(snapshot["interfaces"] == expected_interfaces, "interface coverage or promotion mismatch")
    require(snapshot["ranks"] == {"components": graph_certificate(programme, "components", "requires"),
                                 "tasks": graph_certificate(programme, "tasks", "depends_on")},
            "dependency rank certificate mismatch")
    return programme


def replay(repo, path, row):
    require(repo in PUBLIC, "not a public repository")
    commit = row["commit"]
    require(git(path, "rev-parse", f"{commit}^{{commit}}").decode().strip() == commit, "wrong commit")
    require(git(path, "rev-parse", f"{commit}^{{tree}}").decode().strip() == row["tree"], "wrong tree")
    for name, pin in row["blobs"].items():
        require(object_entry(path, commit, name) == pin, f"source blob mismatch: {name}")
    require((object_entry(path, commit, "ESTATE.toml") is not None) == (row["root_manifest"] == "present"),
            "manifest presence mismatch")


def lean_vectors(snapshot):
    # Name-to-index mapping is validated in Python, and the full generated
    # finite graph is independently checked in Lean. This is not a JSON refinement proof.
    out = ["import InventoryFormal", "", "-- Generated by kernel/integration_inventory.py; do not edit.",
           "namespace InventoryVectors", ""]
    for name, g in snapshot["ranks"].items():
        edges = ", ".join(f"({a}, {b})" for a, b in g["edges"])
        out += [f"def {name}Edges : List (Nat × Nat) := [{edges}]",
                f"theorem {name}_certificate : InventoryFormal.check {len(g['order'])} {name}Edges = true := by decide", ""]
    out += ["end InventoryVectors", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write-vectors", action="store_true")
    ap.add_argument("--fetch-public", action="store_true", help="fetch only immutable public commits into temporary bare repositories")
    ap.add_argument("--observe-main", action="store_true", help="read public main refs without changing any pins")
    ap.add_argument("--checkout", action="append", default=[], metavar="REPO=PATH", help="replay supplied local Git objects")
    args = ap.parse_args()
    snapshot = strict_json(INVENTORY.read_bytes())
    validate(snapshot, PROGRAMME.read_bytes())
    vector = lean_vectors(snapshot)
    if args.write_vectors:
        VECTORS.write_text(vector, encoding="utf-8")
    require(VECTORS.read_text(encoding="utf-8") == vector, "stale Lean graph vectors")
    mapping = dict(x.split("=", 1) for x in args.checkout)
    require(set(mapping) <= PUBLIC and len(mapping) == len(args.checkout), "invalid checkout mapping")
    checked, errors, current = [], {}, {}
    with tempfile.TemporaryDirectory(prefix="estate-inventory-") as temp:
        base = Path(temp)
        for repo in sorted(PUBLIC):
            row = snapshot["repositories"][repo]
            try:
                if repo in mapping:
                    replay(repo, Path(mapping[repo]), row)
                    checked.append(repo)
                elif args.fetch_public:
                    folder = base / repo.split("/")[1]
                    folder.mkdir()
                    git(folder, "init", "--bare", "-q")
                    git(folder, "fetch", "--depth=1", "--no-tags", "https://github.com/" + repo + ".git", row["commit"])
                    replay(repo, folder, row)
                    checked.append(repo)
                if args.observe_main:
                    result = git(base, "ls-remote", "--exit-code", "https://github.com/" + repo + ".git", "refs/heads/main")
                    head, ref = result.decode().strip().split()
                    require(ref == "refs/heads/main", "unexpected ref")
                    digest(head, 40)
                    current[repo] = head
            except (ValueError, KeyError, OSError, subprocess.SubprocessError) as e:
                # No raw stderr is printed: do not leak transport or environment details.
                errors[repo] = type(e).__name__
    print(json.dumps({"inventory": "snapshot-validated", "replayed_public_repositories": checked,
                      "replay_or_observation_failures": errors,
                      "current_refs": classify(snapshot, current), "deployment": "hold-unobserved",
                      "authority": False, "milestone": "hold-pending-review"}, indent=2))
    # A requested replay/observation must never silently succeed on failed access.
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
