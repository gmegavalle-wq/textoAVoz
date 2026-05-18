from datetime import datetime, timedelta, timezone
import unittest

from app.jobs.stores import InMemoryAudioJobStore


class InMemoryAudioJobStoreTest(unittest.TestCase):
    def test_prunes_expired_jobs(self) -> None:
        store = InMemoryAudioJobStore(ttl_seconds=60)
        store.set("job-1", {"status": "queued", "result": None, "error": None})
        store._jobs["job-1"]["updated_at"] = datetime.now(timezone.utc) - timedelta(
            seconds=120
        )

        self.assertIsNone(store.get("job-1"))
