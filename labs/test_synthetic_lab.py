"""New synthetic lab: deterministic UTC timeline and input provenance."""
import hashlib
import json
import unittest
from datetime import datetime, timezone


def timeline(events):
    raw = json.dumps(events, sort_keys=True, separators=(",", ":")).encode()
    rows = []
    for event in events:
        instant = datetime.fromisoformat(event["time"])
        if instant.tzinfo is None:
            raise ValueError("timezone required")
        rows.append((instant.astimezone(timezone.utc), event["id"]))
    return hashlib.sha256(raw).hexdigest(), sorted(rows)

class TimelineTests(unittest.TestCase):
    def test_utc_order(self):
        events = [{"id":"file","time":"2026-01-01T12:00:00+05:30"},
                  {"id":"usb","time":"2026-01-01T06:00:00+00:00"}]
        digest, rows = timeline(events)
        self.assertEqual([r[1] for r in rows], ["usb", "file"])
        self.assertEqual(len(digest), 64)
        self.assertEqual(timeline(events), (digest, rows))
    def test_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            timeline([{"id":"a","time":"2026-01-01T12:00:00"}])

if __name__ == "__main__":
    unittest.main()
