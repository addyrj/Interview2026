"""Simulate an authorized refund with approval and durable operation identity."""

import sqlite3
from contextlib import closing
from tempfile import TemporaryDirectory
from pathlib import Path


class SupportLab:
    def __init__(self, path: Path):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS orders (
                    id TEXT PRIMARY KEY, owner TEXT NOT NULL,
                    amount_paise INTEGER NOT NULL, refunded INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS refunds (
                    owner TEXT NOT NULL, operation_id TEXT NOT NULL,
                    order_id TEXT NOT NULL, amount_paise INTEGER NOT NULL,
                    PRIMARY KEY (owner, operation_id)
                );
                INSERT OR IGNORE INTO orders VALUES ('order-1', 'alice', 600000, 0);
                INSERT OR IGNORE INTO orders VALUES ('order-2', 'alice', 200000, 0);
            """)

    def execute(self, owner: str, order_id: str, operation_id: str,
                reviewer_approved: bool) -> str:
        """The application supplies caller identity and verified reviewer decision."""
        if not operation_id:
            raise ValueError("Missing operation ID")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            order = db.execute(
                "SELECT amount_paise, refunded FROM orders WHERE id=? AND owner=?",
                (order_id, owner),
            ).fetchone()
            if order is None:
                return "unavailable"
            previous = db.execute(
                "SELECT order_id FROM refunds WHERE owner=? AND operation_id=?",
                (owner, operation_id),
            ).fetchone()
            if previous:
                return "completed" if previous[0] == order_id else "operation_conflict"
            amount, refunded = order
            if refunded:
                return "already_refunded"
            if amount > 500_000 and not reviewer_approved:
                return "approval_required"
            db.execute("UPDATE orders SET refunded=1 WHERE id=? AND owner=?",
                       (order_id, owner))
            db.execute("INSERT INTO refunds VALUES (?, ?, ?, ?)",
                       (owner, operation_id, order_id, amount))
            return "completed"


def main() -> None:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "support.db"
        lab = SupportLab(path)
        assert lab.execute("bob", "order-1", "r1", True) == "unavailable"
        assert lab.execute("alice", "order-1", "r1", False) == "approval_required"
        assert lab.execute("alice", "order-1", "r1", True) == "completed"
        # Simulate a lost acknowledgement and service restart.
        restarted = SupportLab(path)
        assert restarted.execute("alice", "order-1", "r1", True) == "completed"
        assert restarted.execute("alice", "order-2", "r1", True) == "operation_conflict"
        assert restarted.execute("alice", "order-1", "r2", True) == "already_refunded"
        with closing(sqlite3.connect(path)) as db, db:
            assert db.execute("SELECT count(*) FROM refunds").fetchone()[0] == 1
        print("Authorization, review, restart and replay passed. One simulated refund recorded.")


if __name__ == "__main__":
    main()
