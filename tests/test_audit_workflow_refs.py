import tempfile
import unittest
from pathlib import Path
from tools.audit_workflow_refs import audit

GOOD = "actions/checkout@" + "a" * 40
BAD = "unknown-owner/unknown-action@" + "b" * 40
POLICY = {"allowed_references": [GOOD], "public_runner_labels": ["ubuntu-latest"], "public_only": True}

class TestAudit(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / ".github/workflows").mkdir(parents=True)
    def tearDown(self):
        self.temp.cleanup()
    def wf(self, text):
        (self.root / ".github/workflows/ci.yml").write_text(text)
    def step(self, ref, runner="ubuntu-latest"):
        self.wf(f"name: test\njobs:\n  ci:\n    runs-on: {runner}\n    steps:\n      - uses: {ref}\n")
    def test_allowed(self):
        self.step(GOOD)
        self.assertEqual(audit(self.root, POLICY)["violations"], [])
    def test_unknown(self):
        self.step(BAD)
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_movable_ref(self):
        self.step("actions/checkout@v4")
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_self_hosted(self):
        self.step(GOOD, "[self-hosted, linux]")
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_dynamic_runner(self):
        self.step(GOOD, "${{ inputs.runner }}")
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_duplicate_keys(self):
        self.wf("jobs:\n  ci:\n    runs-on: ubuntu-latest\n    runs-on: self-hosted\n    steps: []\n")
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_external_reusable(self):
        self.wf("jobs:\n  ci:\n    uses: " + BAD + "\n")
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_local_composite_nested(self):
        self.step("./actions/example")
        action = self.root / "actions/example"
        action.mkdir(parents=True)
        (action / "action.yml").write_text("runs:\n  using: composite\n  steps:\n    - uses: " + BAD + "\n")
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_missing_local(self):
        self.step("./actions/missing")
        self.assertTrue(audit(self.root, POLICY)["violations"])
    def test_local_workflow(self):
        self.wf("jobs:\n  ci:\n    uses: ./.github/workflows/reusable.yml\n")
        (self.root / ".github/workflows/reusable.yml").write_text("jobs:\n  ci:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: " + GOOD + "\n")
        self.assertEqual(audit(self.root, POLICY)["violations"], [])

    def test_require_explicit_permissions(self):
        strict = {**POLICY, "require_explicit_permissions": True}
        self.step(GOOD)
        self.assertTrue(audit(self.root, strict)["violations"])
        self.wf(f"name: test\npermissions:\n  contents: read\njobs:\n  ci:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: {GOOD}\n")
        self.assertEqual(audit(self.root, strict)["violations"], [])
    def test_forbid_pull_request_target(self):
        strict = {**POLICY, "forbid_pull_request_target": True}
        self.wf(f"name: test\non:\n  pull_request_target:\njobs:\n  ci:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: {GOOD}\n")
        self.assertTrue(audit(self.root, strict)["violations"])
    def test_policy_rejects_movable_allowlist_entry(self):
        bad_policy = {**POLICY, "allowed_references": ["actions/checkout@v7"]}
        self.step(GOOD)
        self.assertTrue(audit(self.root, bad_policy)["violations"])

if __name__ == "__main__":
    unittest.main()
