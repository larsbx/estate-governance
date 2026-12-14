import copy
import unittest
from integration_programme import ROOT, LANES, assess, generate_blueprint, sha, strict_json, validate_programme


class IntegrationProgrammeTest(unittest.TestCase):
    def setUp(self):
        self.doc = strict_json((ROOT / "programme.json").read_bytes())
        self.digest = sha(ROOT / "programme.json")
        self.task = next(t for t in self.doc["tasks"] if t["id"] == "evidence")
        self.source = sorted({c["repository"] for c in self.doc["components"] if c["id"] in self.task["owners"]})
        self.expected = [
            {"schema": "estate.integration-request.v1", "programme_sha256": self.digest,
             "task": "evidence", "check": check, "lane": lane,
             "scope": {"chapter": "fixture", "tenant": "test", "project": "integration",
                       "run": "run-1", "task_instance": "evidence-1"},
             "definition_sha256": "1"*64, "policy_sha256": "2"*64, "environment_sha256": "3"*64,
             "sources": [{"repository": repo, "commit": "4"*40, "tree": "5"*40} for repo in self.source],
             "inputs": {"inventory": "6"*64}, "attempt": f"attempt-{check}", "checker": f"checker-{check}"}
            for check, lane in LANES.items()
        ]
        self.receipts = [{"schema": "estate.integration-receipt.v1", "request": copy.deepcopy(r),
                          "result": "passed", "artifacts": ["7"*64], "attestation_sha256": "8"*64}
                         for r in self.expected]

    def assess(self, expected=None, receipts=None):
        return assess(self.doc, self.digest, self.expected if expected is None else expected,
                      self.receipts if receipts is None else receipts)

    def test_blueprint_exact_and_predecessors(self):
        tasks = validate_programme(self.doc)
        blueprint = generate_blueprint(self.doc)
        self.assertEqual(blueprint, strict_json((ROOT / "blueprint.json").read_bytes()))
        wf = blueprint["roadmaps"][0]["workflows"][0]
        self.assertEqual(wf["readiness_contract"]["sop_digest"], sha(ROOT / "SOP.md"))
        self.assertEqual(wf["readiness_contract"]["input_digests"],
                         {"programme": self.digest, "evidence_protocol": sha(ROOT / "evidence-protocol.md")})
        seen = set()
        for row in wf["tasks"]:
            original = tasks[row["id"]]
            self.assertEqual(row["depends_on"], original["depends_on"])
            self.assertLessEqual(set(row["depends_on"]), seen)
            self.assertEqual(row["definition_of_done"], [{"id": c["id"], "description": c["claim"]} for c in original["checks"]])
            seen.add(row["id"])
        self.assertEqual(seen, set(tasks))

    def test_graph_mutations(self):
        for mutate in (
            lambda d: d["tasks"][0]["depends_on"].append("vertical"),
            lambda d: d["tasks"][0]["depends_on"].append("absent"),
            lambda d: d["tasks"][1]["depends_on"].append("inventory"),
            lambda d: d["tasks"][1].update(id=d["tasks"][0]["id"]),
            lambda d: d["components"][0]["requires"].append("keel"),
            lambda d: d["interfaces"][0].update(consumer="absent"),
            lambda d: d["tasks"][0]["checks"].pop(),
            lambda d: d["tasks"][0].update(status="complete"),
        ):
            with self.subTest(mutation=mutate):
                candidate = copy.deepcopy(self.doc)
                mutate(candidate)
                with self.assertRaises(ValueError):
                    validate_programme(candidate)

    def test_valid_remains_unverified(self):
        self.assertEqual(self.assess(), {"status": "candidate-complete-unverified", "authority": False})

    def test_missing_or_duplicate_or_nonpassing(self):
        for receipts in ([], self.receipts[:-1], self.receipts+[self.receipts[0]],
                         [self.receipts[0]]*4):
            self.assertEqual(self.assess(receipts=receipts)["status"], "hold")
        for outcome in ("failed", "error", "cancelled", "inconclusive", "unknown"):
            with self.subTest(outcome=outcome):
                rows = copy.deepcopy(self.receipts)
                rows[0]["result"] = outcome
                self.assertEqual(self.assess(receipts=rows)["status"], "hold")

    def test_exact_request_binding(self):
        for field, value in (("programme_sha256","a"*64), ("definition_sha256","a"*64),
                             ("policy_sha256","a"*64), ("environment_sha256","a"*64),
                             ("attempt","other"), ("checker","other"), ("lane","runtime"),
                             ("inputs",{"inventory":"a"*64}), ("task","source")):
            with self.subTest(field=field):
                rows = copy.deepcopy(self.receipts)
                rows[0]["request"][field] = value
                self.assertEqual(self.assess(receipts=rows)["status"], "hold")
        for field in ("commit", "tree"):
            rows = copy.deepcopy(self.receipts)
            rows[0]["request"]["sources"][0][field] = "a"*40
            self.assertEqual(self.assess(receipts=rows)["status"], "hold")
        rows = copy.deepcopy(self.receipts)
        rows[0]["request"]["scope"]["run"] = "different"
        self.assertEqual(self.assess(receipts=rows)["status"], "hold")

    def test_malformed_and_untrusted_claims(self):
        for change in ({"authority": True}, {"artifacts": []}, {"artifacts": ["7"*64]*2},
                       {"attestation_sha256": "not-a-hash"}, {"request": None}):
            rows = copy.deepcopy(self.receipts)
            rows[0].update(change)
            self.assertEqual(self.assess(receipts=rows)["status"], "hold")
        for malformed in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}'):
            with self.assertRaises(ValueError):
                strict_json(malformed)

    def test_operator_expected_set_is_complete_and_consistent(self):
        for mutate in (
            lambda r: r.pop(),
            lambda r: r[1].update(check="lean", lane="lean"),
            lambda r: r[1]["sources"].pop(),
            lambda r: r[1].update(inputs={}),
            lambda r: r[1].update(definition_sha256="a"*64),
            lambda r: r[1]["scope"].update(run="other"),
        ):
            with self.subTest(mutation=mutate):
                expected = copy.deepcopy(self.expected)
                mutate(expected)
                self.assertEqual(self.assess(expected=expected)["status"], "hold")


if __name__ == "__main__":
    unittest.main()
