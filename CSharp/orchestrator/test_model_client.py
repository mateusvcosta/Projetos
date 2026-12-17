import json
import unittest
from io import BytesIO

from model_client import ModelUnavailable, classify_with_model


class ModelClientTests(unittest.TestCase):
    def test_openai_compatible_response_returns_supported_intent(self):
        def open_request(request, timeout):
            self.assertEqual(request.full_url, "https://model.example/v1/chat/completions")
            self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
            self.assertEqual(timeout, 12)
            body = json.loads(request.data)
            self.assertEqual(body["model"], "test-model")
            self.assertEqual(body["messages"][-1]["content"], "Scale inventory to 3 replicas")
            return BytesIO(b'{"choices":[{"message":{"content":"scale"}}]}')

        self.assertEqual(
            classify_with_model(
                "Scale inventory to 3 replicas",
                "https://model.example/v1/chat/completions",
                "test-model",
                "test-key",
                opener=open_request,
            ),
            "scale",
        )

    def test_unsupported_model_intent_fails_closed(self):
        def open_request(request, timeout):
            return BytesIO(b'{"choices":[{"message":{"content":"delete"}}]}')

        self.assertEqual(
            classify_with_model("Delete a deployment", "https://model.example", "test-model",
                                opener=open_request),
            "unknown",
        )

    def test_invalid_response_raises_model_unavailable(self):
        def open_request(request, timeout):
            return BytesIO(b'{"unexpected": true}')

        with self.assertRaises(ModelUnavailable):
            classify_with_model("Scale inventory to 3", "https://model.example", "test-model",
                                opener=open_request)

    def test_missing_model_name_raises_model_unavailable(self):
        with self.assertRaises(ModelUnavailable):
            classify_with_model("Scale inventory to 3", "https://model.example", "")


if __name__ == "__main__":
    unittest.main()
