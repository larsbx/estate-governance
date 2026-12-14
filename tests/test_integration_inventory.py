import copy
from pathlib import Path
import subprocess
import tempfile
import unittest

from integration_inventory import (PROGRAMME, INVENTORY, VECTORS, PUBLIC, classify, graph_certificate,
                                   lean_vectors, object_entry, replay, validate, strict_json, git)
from check_formal import require_inventory_counterexample


class InventoryTest(unittest.TestCase):
    def setUp(self):
        self.raw = PROGRAMME.read_bytes()
        self.snapshot = strict_json(INVENTORY.read_bytes())

    def test_actual_snapshot_and_vectors(self):
        d = validate(self.snapshot, self.raw)
        self.assertEqual(lean_vectors(self.snapshot), VECTORS.read_text())
        self.assertEqual(len(self.snapshot["components"]), 17)
        self.assertEqual(len(self.snapshot["interfaces"]), 17)
        self.assertEqual(len(self.snapshot["repositories"]), 7)
        self.assertEqual(len(d["tasks"]), 12)
        self.assertTrue(all(a < b for g in self.snapshot["ranks"].values() for a, b in g["edges"]))

    def test_graph_controls(self):
        d = strict_json(self.raw)
        for change in (lambda x: x["components"][0]["requires"].append("keel"),
                       lambda x: x["components"][0]["requires"].append("nonexistent")):
            candidate = copy.deepcopy(d)
            change(candidate)
            with self.assertRaises(ValueError):
                graph_certificate(candidate, "components", "requires")

    def test_mutations_hold_or_refuse(self):
        for mutate in (
            lambda s: s["components"].pop("task_core"),
            lambda s: s["components"]["channels"].update(authority="admitted"),
            lambda s: s["components"]["bridge"].update(deployment="active"),
            lambda s: s["components"]["graft"].update(source_scope="public-source-observed"),
            lambda s: s["repositories"]["larsbx/dev-ops"].update(commit="0"*40),
            lambda s: s["repositories"]["larsbx/biz-kit"]["blobs"].pop("mix.lock"),
            lambda s: s["repositories"]["larsbx/biz-kit"].update(root_manifest="present"),
            lambda s: s["repositories"]["larsbx/biz-kit"].update(commit="main"),
            lambda s: s["interfaces"][0].update(status="accepted"),
            lambda s: s["interfaces"].pop(),
            lambda s: s["ranks"]["components"]["edges"].pop(),
            lambda s: s["ranks"]["tasks"]["order"].reverse(),
            lambda s: s.update(programme_sha256="0"*64),
        ):
            with self.subTest(mutation=mutate):
                bad = copy.deepcopy(self.snapshot)
                mutate(bad)
                with self.assertRaises((ValueError, KeyError, TypeError)):
                    validate(bad, self.raw)

    def test_ref_drift_and_inaccessibility_never_promote(self):
        current = {r: self.snapshot["repositories"][r]["commit"] for r in PUBLIC}
        current.update({"larsbx/biz-kit": "0"*40, "larsbx/the-bridge": None, "larsbx/ship": "0"*40})
        result = classify(self.snapshot, current)
        self.assertEqual(result["larsbx/estate-governance"], "ref-matches-snapshot")
        self.assertEqual(result["larsbx/biz-kit"], "hold-drift")
        self.assertEqual(result["larsbx/the-bridge"], "hold-unobserved")
        self.assertEqual(result["larsbx/ship"], "hold-restricted")
        self.assertEqual(self.snapshot["components"]["task_core"]["authority"], "not-admitted")

    def test_read_only_git_object_controls(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            git(p, "init", "-q")
            (p / "README.md").write_text("fixture")
            (p / "link").symlink_to("README.md")
            git(p, "add", ".")
            git(p, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test", "commit", "-qm", "fixture")
            commit = git(p, "rev-parse", "HEAD").decode().strip()
            row = {"commit": commit, "tree": git(p, "rev-parse", "HEAD^{tree}").decode().strip(),
                   "root_manifest": "absent", "blobs": {"README.md": object_entry(p, commit, "README.md")}}
            replay("larsbx/spruce-goose", p, row)
            (p / "README.md").write_text("uncommitted substitution")
            replay("larsbx/spruce-goose", p, row)
            with self.assertRaises(ValueError):
                object_entry(p, commit, "link")
            for change in (
                lambda r: r.update(tree="0"*40),
                lambda r: r.update(root_manifest="present"),
                lambda r: r["blobs"]["README.md"].update(sha256="0"*64),
                lambda r: r["blobs"].update(absent={"blob":"0"*40,"sha256":"0"*64}),
            ):
                with self.subTest(change=change):
                    bad = copy.deepcopy(row)
                    change(bad)
                    with self.assertRaises(ValueError):
                        replay("larsbx/spruce-goose", p, bad)
            with self.assertRaises(ValueError):
                replay("larsbx/ship", p, row)
            with self.assertRaises(subprocess.CalledProcessError):
                replay("larsbx/spruce-goose", p / "inaccessible", row)

    def test_negative_control_not_arbitrary_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.json"
            path.write_text('{"states":[]}')
            with self.assertRaises(RuntimeError):
                require_inventory_counterexample({"exit_code": 1}, "error: parsing failed", path)
            with self.assertRaises(RuntimeError):
                require_inventory_counterexample({"exit_code": 1},
                    "[violation] Found an issue\nerror: Invariant violated", path)
