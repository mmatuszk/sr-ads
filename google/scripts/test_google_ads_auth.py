"""Offline tests: credential routing must never call live OAuth or Ads."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from google_ads_auth import ADS_SCOPE, load_ads_client


class AdsAuthTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "oauth.json"
        self.env = patch.dict(os.environ, {"SR_GOOGLE_ADS_OAUTH_FILE": str(self.path)})
        self.env.start()
        self.addCleanup(self.env.stop)

    def write(self, scopes=None):
        self.path.write_text(json.dumps({
            "client_id": "fake-id", "client_secret": "fake-secret",
            "refresh_token": "fake-refresh", "scopes": scopes or [ADS_SCOPE],
        }))
        self.path.chmod(0o600)

    @patch("google_ads_auth.GoogleAdsClient.load_from_dict")
    def test_missing_fails_closed(self, mocked):
        with self.assertRaisesRegex(RuntimeError, "missing"):
            load_ads_client({})
        mocked.assert_not_called()

    @patch("google_ads_auth.GoogleAdsClient.load_from_dict")
    def test_explicit_refresh_token_routing(self, mocked):
        self.write()
        original = {"developer_token": "fake-dev", "login_customer_id": "123",
                    "use_application_default_credentials": True}
        load_ads_client(original, version="v25")
        settings = mocked.call_args.args[0]
        self.assertNotIn("use_application_default_credentials", settings)
        self.assertEqual(settings["refresh_token"], "fake-refresh")
        self.assertEqual(settings["login_customer_id"], "123")
        self.assertEqual(mocked.call_args.kwargs, {"version": "v25"})
        self.assertTrue(original["use_application_default_credentials"])

    @patch("google_ads_auth.GoogleAdsClient.load_from_dict")
    def test_cloud_scope_rejected(self, mocked):
        self.write([ADS_SCOPE, "https://www.googleapis.com/auth/cloud-platform"])
        with self.assertRaisesRegex(RuntimeError, "only"):
            load_ads_client({})
        mocked.assert_not_called()

    @unittest.skipIf(os.name == "nt", "Windows uses filesystem ACLs")
    @patch("google_ads_auth.GoogleAdsClient.load_from_dict")
    def test_public_permissions_rejected(self, mocked):
        self.write()
        self.path.chmod(0o644)
        with self.assertRaisesRegex(RuntimeError, "600"):
            load_ads_client({})
        mocked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
