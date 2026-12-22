import json
import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import organic_performance as op


class CollectorTests(unittest.TestCase):
    @patch.object(op.subprocess, "run")
    def test_refresh_only_in_tracker_near_expiry(self, run):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.json"
            path.write_text(
                json.dumps({"scope": "pins:read boards:read", "expires_in": 2592000})
            )
            path.chmod(0o600)
            with patch.object(op, "CONFIG", path):
                op.organic_config(True)
                run.assert_not_called()
                with patch.object(
                    op.time, "time", return_value=path.stat().st_mtime + 2592000
                ):
                    op.organic_config(False)
                    run.assert_not_called()
                    run.return_value.returncode = 0
                    op.organic_config(True)
                    run.assert_called_once()
                    self.assertEqual(
                        run.call_args.args[0][-2:], ["--config", str(path)]
                    )
                    run.return_value.returncode = 1
                    with self.assertRaises(op.Incomplete):
                        op.organic_config(True)

    def setUp(self):
        self.end = date(2026, 12, 20)
        self.dates = [
            (self.end - timedelta(days=i)).isoformat() for i in reversed(range(65))
        ]
        self.owner = {"username": op.OWNER}
        self.days = [
            {"date": d, "data_status": "READY", "metrics": dict.fromkeys(op.METRICS, 1)}
            for d in self.dates
        ]

    def get(self, path, **params):
        if path == "boards":
            return {
                "items": [
                    {
                        "id": "1",
                        "owner": self.owner,
                        "name": "Decor",
                        "privacy": "PUBLIC",
                        "is_ads_only": False,
                        "pin_count": 3,
                    },
                    {"privacy": "PROTECTED"},
                ]
            }
        if path == "boards/1/pins":
            pin = {
                "board_id": "1",
                "board_owner": self.owner,
                "is_owner": True,
                "creative_type": "VIDEO",
                "created_at": self.dates[0],
            }
            if "bookmark" not in params:
                return {"items": [dict(pin, id="10")], "bookmark": "more"}
            return {
                "items": [
                    dict(pin, id="11", parent_pin_id="10"),
                    dict(pin, id="12", is_owner=False),
                ]
            }
        self.assertEqual(path, "pins/10/analytics")
        return {"all": {"daily_metrics": self.days}}

    def test_incomplete_day_and_copies(self):
        self.days[-1]["data_status"] = "PROCESSING"
        self.days[-2]["data_status"] = "BEFORE_PIN_CREATED"
        data = op.collect(self.get, self.end)
        self.assertEqual(
            data["counts"], {"boards": 1, "other_accounts": 1, "copies": 1}
        )
        self.assertEqual(data["dates"][-1], self.dates[-2])
        self.assertEqual(len(data["pins"][0]["daily"]), 60)
        self.assertEqual(data["pins"][0]["daily"][-1], [0, 0, 0, 0])
        self.days[-9]["data_status"] = "PROCESSING"
        with self.assertRaises(op.Incomplete):
            op.collect(self.get, self.end)

    @patch.object(op, "reader")
    def test_preserve_previous_snapshot(self, reader):
        reader.side_effect = op.Incomplete("offline")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "cached.json"
            old = json.dumps({"dates": ["2001-01-01"]})
            path.write_text(old)
            with self.assertRaises(op.Incomplete):
                op.refresh(path)
            self.assertEqual(path.read_text(), old)
