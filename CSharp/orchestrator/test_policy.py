import unittest

from policy import plan


class PolicyTests(unittest.TestCase):
    def proposal(self, text, **kwargs):
        return plan(text, {"gateway", "members", "events", "documents", "inventory"}, 4, 12, **kwargs)

    def test_scale_documents(self):
        self.assertEqual(self.proposal("Escala o serviço documents para 3 réplicas"),
                         {"action": "scale", "service": "documents", "value": 3})

    def test_quota(self):
        self.assertEqual(self.proposal("Define a quota de CPU do namespace em 6 cores"),
                         {"action": "quota", "value": 6})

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
