"""Retention policies for Studio history and artifacts."""
from datetime import datetime, timezone, timedelta

class RetentionPolicy:
    def __init__(self, max_history: int = 1000, max_age_days: int = 30) -> None:
        self.max_history = max_history
        self.max_age_days = max_age_days

    def cutoff(self) -> datetime:
        return datetime.now(timezone.utc) - timedelta(days=self.max_age_days)
