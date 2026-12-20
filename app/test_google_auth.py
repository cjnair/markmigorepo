import unittest
from urllib.parse import parse_qs, urlsplit
from google_auth import authorization_url, pkce_pair


class GoogleOAuthHelpers(unittest.TestCase):
    def test_pkce_pair_and_authorization_url(self):
        verifier, challenge = pkce_pair()
        self.assertGreaterEqual(len(verifier), 43)
        self.assertEqual(len(challenge), 43)
        url = authorization_url(
            "client-id", "https://portal.example/auth/google/callback",
            "random-state", challenge,
        )
        params = parse_qs(urlsplit(url).query)
        self.assertEqual(params["response_type"], ["code"])
        self.assertEqual(params["state"], ["random-state"])
        self.assertEqual(params["code_challenge"], [challenge])
        self.assertEqual(params["code_challenge_method"], ["S256"])
        self.assertIn("openid email profile", params["scope"])


if __name__ == "__main__":
    unittest.main()
