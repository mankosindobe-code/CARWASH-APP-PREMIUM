
import time


class LoginProtection:
    def __init__(self, max_attempts=5, lockout_seconds=60):
        self.max_attempts = max_attempts
        self.lockout_seconds = lockout_seconds
        self.attempts = {}

    def is_locked(self, email):
        email = email.strip().lower()
        record = self.attempts.get(email)

        if not record:
            return False

        if record["locked_until"] > time.time():
            return True

        if record["locked_until"]:
            self.attempts.pop(email, None)

        return False

    def record_failed_attempt(self, email):
        email = email.strip().lower()

        record = self.attempts.setdefault(
            email,
            {"count": 0, "locked_until": 0},
        )

        record["count"] += 1

        if record["count"] >= self.max_attempts:
            record["locked_until"] = (
                time.time() + self.lockout_seconds
            )

    def record_successful_login(self, email):
        email = email.strip().lower()
        self.attempts.pop(email, None)

    def remaining_attempts(self, email):
        email = email.strip().lower()
        record = self.attempts.get(email)

        if not record:
            return self.max_attempts

        return max(0, self.max_attempts - record["count"])
