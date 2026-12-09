"""Static optional profile tests. No formal execution or authority claim."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("estate_audit", Path(__file__).resolve().parents[1] / "kernel/audit_estate_layout.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class CorrespondenceProfile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.manifest_path = self.root / "formal/correspondence/manifest.json"
        for name in ("ARCHITECTURE.md", "src/main.py", "docs/scope.md", "tools/formal.py",
                     "proof/Scope.lean", "model/scope.qnt", "tools/check_correspondence.py"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("fixture; no formal evidence\n")
        self.data = {
            "version": 3, "template": "estate-repository-v3",
            "repo": {"id": "consumer", "slug": "larsbx/consumer", "class": "research",
                     "layer": 3, "band": "EXPLORE", "stage": "candidate", "inv": []},
            "origin": {"decided_by": "proposed", "chats": [], "artifacts": []},
            "principles": {"ordering": ["authority", "domain"], "disagreement": "fail_closed",
                "empty_silos": "forbidden", "generated_surfaces": "derived_only", "vendor_code": "non_local",
                "experimental_code": "non_authoritative"},
            "authority": {"acceptance_authority": False},
            "formalization": {"scope": "docs/scope.md", "gate": "tools/formal.py",
                              "implementation_paths": ["src/main.py"],
                              "lean": {"toolchain": "leanprover/lean4:v4.34.1", "sources": ["proof/Scope.lean"],
                                       "obligations": ["Scope.theorem"]},
                              "quint": {"toolchain": "@informalsystems/quint@0.33.1", "sources": ["model/scope.qnt"],
                                        "obligations": ["safe"]}},
            "dep": [{"id": "estate-governance", "rev": "a" * 40,
                     "pin": "sha256:" + audit.sha256(Path(audit.__file__))}],
            "exports": {"names": []},
        }

    def activate(self, mode):
        self.data["dep"].append({"id": "formal-link", "rev": "b" * 40, "pin": "sha256:" + "c" * 64})
        self.profile = {"schema": "estate.formal-correspondence.v1", "profile": "formal-link.manifest.v1",
                        "manifest": "formal/correspondence/manifest.json", "gate": "tools/check_correspondence.py",
                        "mode": mode, "framework_rev": "b" * 40, "framework_pin": "sha256:" + "c" * 64}
        self.data["formalization"]["correspondence"] = self.profile
        self.doc = {"schema": "formal-link.manifest.v1", "repository": "larsbx/consumer",
                    "links": {"scope.rule": {"stage": "I6" if mode == "enforced" else "I0",
                      "reviewed": mode == "enforced", "implementation_paths": ["src/main.py"],
                      "model": {"kind": "quint", "invariant": "safe", "sources": ["model/scope.qnt"]},
                      "lean": {"sources": ["proof/Scope.lean"], "theorems": ["Scope.theorem"],
                               "witnesses": ["Scope.witness"], "controls": ["Scope.control"]}}}}
        if mode == "enforced":
            self.profile["lean_links"] = {"Scope.theorem": "scope.rule"}
            self.profile["quint_links"] = {"safe": "scope.rule"}
        self.save()

    def save(self):
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        self.manifest_path.write_text(json.dumps(self.doc))

    def test_unadopted_v3_is_unchanged(self):
        audit.validate(self.data, self.root)

    def test_candidate_is_not_admitted(self):
        self.activate("candidate")
        audit.validate(self.data, self.root)
        self.assertFalse(self.data["authority"]["acceptance_authority"])
        self.assertEqual(self.data["repo"]["stage"], "candidate")

    def test_enforced_mappings_pass_static_only(self):
        self.activate("enforced")
        audit.validate(self.data, self.root)
        self.assertEqual(self.data["repo"]["stage"], "candidate")

    def test_wrong_pin(self):
        self.activate("enforced")
        self.profile["framework_pin"] = "sha256:" + "d" * 64
        with self.assertRaisesRegex(AssertionError, "dependency pin mismatch"):
            audit.validate(self.data, self.root)

    def test_missing_lean_lane_even_with_profile(self):
        self.activate("enforced")
        del self.data["formalization"]["lean"]
        with self.assertRaisesRegex(AssertionError, "lean is required"):
            audit.validate(self.data, self.root)

    def test_missing_quint_lane_even_with_profile(self):
        self.activate("enforced")
        del self.data["formalization"]["quint"]
        with self.assertRaisesRegex(AssertionError, "quint is required"):
            audit.validate(self.data, self.root)

    def test_missing_obligation_mapping(self):
        self.activate("enforced")
        self.profile["lean_links"] = {}
        with self.assertRaisesRegex(AssertionError, "mapping must cover exactly"):
            audit.validate(self.data, self.root)

    def test_other_repository(self):
        self.activate("enforced")
        self.doc["repository"] = "larsbx/other"
        self.save()
        with self.assertRaisesRegex(AssertionError, "repository mismatch"):
            audit.validate(self.data, self.root)

    def test_unreviewed_link(self):
        self.activate("enforced")
        self.doc["links"]["scope.rule"]["reviewed"] = False
        self.save()
        with self.assertRaisesRegex(AssertionError, "no admitted replay"):
            audit.validate(self.data, self.root)

    def test_unrelated_theorem(self):
        self.activate("enforced")
        self.doc["links"]["scope.rule"]["lean"]["theorems"] = ["Scope.unrelated"]
        self.save()
        with self.assertRaisesRegex(AssertionError, "unrelated Lean"):
            audit.validate(self.data, self.root)

    def test_unrelated_model(self):
        self.activate("enforced")
        self.doc["links"]["scope.rule"]["model"]["invariant"] = "other"
        self.save()
        with self.assertRaisesRegex(AssertionError, "unrelated Quint"):
            audit.validate(self.data, self.root)

    def test_missing_implementation(self):
        self.activate("enforced")
        self.doc["links"]["scope.rule"]["implementation_paths"] = ["tools/formal.py"]
        self.save()
        with self.assertRaisesRegex(AssertionError, "implementation coverage"):
            audit.validate(self.data, self.root)

    def test_duplicate_json_is_refused(self):
        self.activate("enforced")
        self.manifest_path.write_text('{"schema":"x","schema":"formal-link.manifest.v1"}')
        with self.assertRaisesRegex(AssertionError, "duplicate JSON key"):
            audit.validate(self.data, self.root)

    def test_gate_escape(self):
        self.activate("candidate")
        self.profile["gate"] = "../outside.py"
        with self.assertRaises(AssertionError):
            audit.validate(self.data, self.root)

    def test_no_flags_to_promote(self):
        self.activate("candidate")
        self.profile["status"] = "passed"
        with self.assertRaisesRegex(AssertionError, "unsupported fields"):
            audit.validate(self.data, self.root)


if __name__ == "__main__":
    unittest.main()
