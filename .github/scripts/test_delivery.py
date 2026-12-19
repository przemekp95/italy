import unittest
from delivery import decide


class Delivery(unittest.TestCase):
    def test_only_known_inputs_can_skip(self):
        for paths in (["README.md"], ["docs/verification.md", ".github/scripts/report-pr-main.cjs"]):
            self.assertEqual(decide(paths, lambda: True), "skip")
            self.assertEqual(decide(paths, lambda: False), "publish")

    def test_renamed_deleted_shared_and_unknown(self):
        for path in ["site/app.js", "docs/shared-brand.json", ".github/workflows/production.yml",
                     "docs/guide.md", "README.md\nother", "package.json"]:
            self.assertEqual(decide(["README.md", path], lambda: True), "publish")
        self.assertEqual(decide([], lambda: True), "publish")

    def test_green_workflow_without_deployment_proof_is_not_enough(self):
        import json
        from unittest.mock import patch
        from delivery import previous_ok
        run = dict(head_sha="a"*40, event="push", head_branch="main",
                   conclusion="success", id=4, run_attempt=1)
        runs = json.dumps(dict(total_count=1, workflow_runs=[run]))
        with patch.dict("os.environ", GITHUB_REPOSITORY="example/project"):
            for marker, expected in [("skipped", False), ("success", True)]:
                jobs = [{"name":"verify", "conclusion":"success", "steps":[
                    {"name":"No release inputs changed","conclusion":marker}]},
                        {"name":"deploy-pages", "conclusion":"skipped"}]
                with patch("delivery.subprocess.check_output", side_effect=[
                        runs, json.dumps({"jobs":jobs})]):
                    self.assertEqual(previous_ok(run["head_sha"]), expected)
