import tempfile
from pathlib import Path

import core.database as db


def test_database():

    with tempfile.TemporaryDirectory() as temp_dir:

        # Use a temporary test database
        db.DATABASE_DIR = Path(temp_dir)
        db.DATABASE_PATH = (
            db.DATABASE_DIR / "test.db"
        )

        db.init_database()

        first_id = db.save_scan(
            sender="security@example.com",
            subject="[TEST] Verify your account",
            body="Please verify your account immediately.",
            prediction="Phishing",
            confidence=0.95
        )

        db.save_scan(
            sender="professor@example.com",
            subject="[TEST] Assignment reminder",
            body="Remember to submit your assignment.",
            prediction="Legitimate",
            confidence=0.92
        )

        db.save_scan(
            sender="support@example.com",
            subject="[TEST] Password expiration",
            body="Your password expires today.",
            prediction="Phishing",
            confidence=0.88
        )

        stats = db.get_statistics()

        assert stats["total"] == 3
        assert stats["phishing"] == 2
        assert stats["legitimate"] == 1

        print("PASS: Database statistics")

        assert len(db.get_scans()) == 3

        print("PASS: Record retrieval")

        assert len(
            db.get_scans(prediction="Phishing")
        ) == 2

        print("PASS: Classification filtering")

        assert len(
            db.get_scans(search="Assignment")
        ) == 1

        print("PASS: Email search")

        db.delete_scan(first_id)

        assert db.get_statistics()["total"] == 2

        print("PASS: Record deletion")

        print("\nAll database tests passed.")


if __name__ == "__main__":
    test_database()