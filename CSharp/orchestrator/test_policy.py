import unittest

from policy import kubectl_args, plan


class PolicyTests(unittest.TestCase):
    def proposal(self, text, **kwargs):
        return plan(
            text,
            {"gateway", "members", "events", "documents", "inventory", "checklists"},
            4,
            12,
            default_cpu_quota=8,
            **kwargs,
        )

    def test_scale_documents(self):
        self.assertEqual(self.proposal("Escala o serviço documents para 3 réplicas"),
                         {"action": "scale", "service": "documents", "value": 3})

    def test_quota(self):
        self.assertEqual(self.proposal("Define a quota de CPU do namespace em 6 cores"),
                         {"action": "quota", "value": 6})

    def test_strict_cpu_request_uses_configured_default(self):
        self.assertEqual(
            self.proposal("Garante limites estritos de CPU no namespace"),
            {"action": "quota", "value": 8},
        )

    def test_default_quota_must_fit_policy(self):
        with self.assertRaises(ValueError):
            plan(
                "Garante limites estritos de CPU no namespace",
                {"gateway", "members", "events", "documents", "inventory", "checklists"},
                4,
                6,
                default_cpu_quota=8,
            )

    def test_scale_checklists(self):
        self.assertEqual(
            self.proposal("Escala o serviço checklists para 2 réplicas"),
            {"action": "scale", "service": "checklists", "value": 2},
        )

    def test_reject_out_of_bounds(self):
        for text in ("Escala inventory para 5 réplicas", "Escala inventory para 0 réplicas",
                     "Define a quota de CPU do namespace em 13 cores"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.proposal(text)

    def test_reject_other_targets(self):
        for text in ("Escala mongo para 3 réplicas", "Escala inventory no namespace prod para 3 réplicas",
                     "Escala documents e events para 2 réplicas"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.proposal(text)

    def test_reject_ambiguous_values(self):
        for value in ("-3", "2.5", "2 ou 3", "+2", "2 millicores"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.proposal(f"Define a quota de CPU do namespace em {value}")

    def test_reject_negative_instruction(self):
        with self.assertRaises(ValueError):
            self.proposal("Não escala inventory para 3 réplicas")

    def test_model_cannot_override_policy(self):
        for action in ("delete", "scale"):
            with self.subTest(action=action), self.assertRaises(ValueError):
                self.proposal("Escala documents para 50 réplicas", classifier=lambda _: action)

    def test_scale_command_targets_release_deployment(self):
        self.assertEqual(
            kubectl_args(
                {"action": "scale", "service": "documents", "value": 3},
                "scc",
                "demo",
            ),
            [
                "kubectl",
                "scale",
                "deployment/scc-documents",
                "--replicas=3",
                "--namespace",
                "demo",
            ],
        )

    def test_quota_command_uses_json_merge_patch(self):
        self.assertEqual(
            kubectl_args({"action": "quota", "value": 6}, "scc", "demo"),
            [
                "kubectl",
                "patch",
                "resourcequota",
                "scc-budget",
                "--namespace",
                "demo",
                "--type=merge",
                "--patch",
                '{"spec":{"hard":{"limits.cpu":"6"}}}',
            ],
        )
