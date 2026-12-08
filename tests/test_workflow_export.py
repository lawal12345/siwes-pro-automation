import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / "workflows" / "verification.json"


def connection_targets(value):
    if isinstance(value, dict):
        if isinstance(value.get("node"), str):
            yield value["node"]
        else:
            for child in value.values():
                yield from connection_targets(child)
    elif isinstance(value, list):
        for child in value:
            yield from connection_targets(child)


class WorkflowExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = json.loads(WORKFLOW_PATH.read_text(encoding="utf-8"))
        cls.nodes = cls.workflow["nodes"]

    def test_export_is_inactive_and_has_no_execution_data(self):
        self.assertFalse(self.workflow["active"])
        self.assertEqual(self.workflow.get("pinData"), {})

    def test_node_names_and_ids_are_unique(self):
        names = [node["name"] for node in self.nodes]
        identifiers = [node["id"] for node in self.nodes]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_connections_resolve_to_exported_nodes(self):
        names = {node["name"] for node in self.nodes}
        for source, outputs in self.workflow["connections"].items():
            self.assertIn(source, names)
            for target in connection_targets(outputs):
                self.assertIn(target, names)

    def test_credentials_are_not_embedded(self):
        for node in self.nodes:
            self.assertNotIn("credentials", node)
        firestore_nodes = [
            node for node in self.nodes
            if node["type"] == "n8n-nodes-base.googleFirebaseCloudFirestore"
        ]
        self.assertTrue(firestore_nodes)
        for node in firestore_nodes:
            self.assertEqual(node["parameters"]["projectId"], "YOUR_FIREBASE_PROJECT_ID")

    def test_export_has_no_common_provider_key_formats(self):
        serialized = json.dumps(self.workflow)
        patterns = (
            r"AIza[0-9A-Za-z_-]{35}",
            r"AKIA[0-9A-Z]{16}",
            r"gh[pousr]_[A-Za-z0-9]{20,}",
            r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}",
            r"(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{20,}",
            r"-{5}BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-{5}",
        )
        for pattern in patterns:
            self.assertNotRegex(serialized, pattern)

    def test_snapshot_contains_five_webhook_entrypoints(self):
        webhooks = [
            node for node in self.nodes
            if node["type"] == "n8n-nodes-base.webhook"
        ]
        self.assertEqual(len(webhooks), 5)

    def test_architecture_is_text_only_and_included_in_readme(self):
        architecture = ROOT / "architecture" / "workflow-architecture.txt"
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(architecture.is_file())
        self.assertFalse((ROOT / "architecture" / "workflow-diagram.png").exists())
        self.assertIn("workflow-architecture.txt", readme)
        self.assertIn("\u250c", architecture.read_text(encoding="utf-8"))

    def test_export_contains_no_em_dash_or_double_hyphen(self):
        text = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.assertNotIn("\u2014", text)
        self.assertNotIn("-" * 2, text)

    def test_public_text_has_no_em_dash_or_double_hyphen_punctuation(self):
        double_hyphen = "-" * 2
        for path in (ROOT / "README.md", ROOT / "tests" / "test-cases.json"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text)
            self.assertNotIn(double_hyphen, text)


if __name__ == "__main__":
    unittest.main()
