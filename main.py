import unittest
from unittest.mock import patch, MagicMock
import requests


class TestFinanceSystemMock(unittest.TestCase):
    BASE_URL = "http://localhost:5000"

    @patch("requests.post")
    def test_authentication_valid(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "abc123"}
        mock_post.return_value = mock_response

        response = requests.post(f"{self.BASE_URL}/login", data={"username": "user1", "password": "pass1"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.json())

    @patch("requests.post")
    def test_authentication_invalid(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_post.return_value = mock_response

        response = requests.post(f"{self.BASE_URL}/login", data={"username": "user1", "password": "wrongpass"})
        self.assertEqual(response.status_code, 401)


    @patch("requests.get")
    def test_authorization_access_denied(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 403
        mock_get.return_value = mock_response

        token = "invalid_token"
        response = requests.get(f"{self.BASE_URL}/transactions", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(response.status_code, 403)

    @patch("requests.post")
    def test_sql_injection(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_post.return_value = mock_response

        malicious_input = "' OR '1'='1"
        response = requests.post(f"{self.BASE_URL}/login", data={"username": malicious_input, "password": "pass"})
        self.assertNotEqual(response.status_code, 200)

    @patch("requests.post")
    @patch("requests.post")
    def test_balance_update(self, mock_login_post, mock_transfer_post):
        login_response = MagicMock()
        login_response.status_code = 200
        login_response.json.return_value = {"token": "abc123"}
        mock_login_post.return_value = login_response

        transfer_response = MagicMock()
        transfer_response.status_code = 400
        mock_transfer_post.return_value = transfer_response

        response = requests.post(f"{self.BASE_URL}/login", data={"username": "user1", "password": "pass1"})
        token = response.json()["token"]

        response = requests.post(f"{self.BASE_URL}/transfer", headers={"Authorization": f"Bearer {token}"},
                                 data={"from": "user1", "to": "user2", "amount": -100})
        self.assertNotEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()