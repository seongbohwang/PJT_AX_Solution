from django.test import TestCase
from django.urls import reverse


class ChatTests(TestCase):
    def test_chat_page_renders(self):
        response = self.client.get(reverse("chat"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "LLM 채팅")

    def test_chat_returns_demo_answer(self):
        response = self.client.post(
            reverse("chat"),
            data='{"message":"안녕하세요"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("안녕하세요", response.json()["answer"])

    def test_empty_message_is_rejected(self):
        response = self.client.post(
            reverse("chat"),
            data='{"message":"  "}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_chat_api_returns_demo_answer(self):
        csrf_response = self.client.get(reverse("chat-csrf"))
        csrf_token = self.client.cookies["csrftoken"].value

        response = self.client.post(
            reverse("chat-api"),
            data='{"message":"Vue 연동"}',
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(csrf_response.status_code, 200)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Vue 연동", response.json()["answer"])

    def test_chat_api_returns_english_demo_answer(self):
        response = self.client.post(
            reverse("chat-api"),
            data='{"message":"Hello","language":"en"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Demo mode is active", response.json()["answer"])

# Create your tests here.
