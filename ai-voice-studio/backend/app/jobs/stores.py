from datetime import datetime, timedelta, timezone
from threading import Lock


class InMemoryAudioJobStore:
    def __init__(self, ttl_seconds: int = 3600) -> None:
        self._jobs: dict[str, dict] = {}
        self._lock = Lock()
        self._ttl = timedelta(seconds=ttl_seconds)

    def set(self, job_id: str, data: dict) -> None:
        with self._lock:
            existing = self._jobs.get(job_id, {})
            created_at = existing.get("created_at") or self._now()
            self._jobs[job_id] = {
                "job_id": job_id,
                "created_at": created_at,
                "updated_at": self._now(),
                **data,
            }

    def get(self, job_id: str) -> dict | None:
        self.prune_expired()
        with self._lock:
            job = self._jobs.get(job_id)
            return dict(job) if job else None

    def prune_expired(self) -> None:
        expires_before = self._now() - self._ttl
        with self._lock:
            expired_job_ids = [
                job_id
                for job_id, job in self._jobs.items()
                if job.get("updated_at", expires_before) < expires_before
            ]
            for job_id in expired_job_ids:
                self._jobs.pop(job_id, None)

    def _now(self) -> datetime:
        return datetime.now(timezone.utc)
