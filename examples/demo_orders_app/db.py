"""SQLite order repository with controllable failure modes for CAUSAL demo."""

import sqlite3
from pathlib import Path
from typing import Any


class OrderRepository:
    """Order storage supporting healthy mode and controlled local DB failures."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.broken_db_path = db_path.parent / "uninitialized_orders.db"
        self.mode: str = "healthy"  # healthy | missing_table | unreachable_db

    def initialize(self) -> None:
        """Initialize schema for the healthy database."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    total_cents INTEGER NOT NULL
                )
                """
            )
            conn.commit()

    def _target_connection_path(self) -> Path:
        if self.mode == "missing_table":
            return self.broken_db_path
        if self.mode == "unreachable_db":
            return self.db_path.parent / "nonexistent_dir_x99" / "orders.db"
        return self.db_path

    def create_order(self, item: str, quantity: int, total_cents: int) -> dict[str, Any]:
        """Insert a new order; fails naturally when DB mode simulates misconfiguration."""
        target = self._target_connection_path()
        conn = sqlite3.connect(target, timeout=1.0)
        try:
            cursor = conn.execute(
                "INSERT INTO orders (item, quantity, total_cents) VALUES (?, ?, ?)",
                (item, quantity, total_cents),
            )
            conn.commit()
            return {
                "id": cursor.lastrowid,
                "item": item,
                "quantity": quantity,
                "total_cents": total_cents,
                "db_path": str(target),
            }
        finally:
            conn.close()

    def list_orders(self) -> list[dict[str, Any]]:
        """Read existing orders from active target database."""
        target = self._target_connection_path()
        conn = sqlite3.connect(target, timeout=1.0)
        try:
            rows = conn.execute("SELECT id, item, quantity, total_cents FROM orders ORDER BY id DESC LIMIT 50").fetchall()
            return [
                {"id": r[0], "item": r[1], "quantity": r[2], "total_cents": r[3]}
                for r in rows
            ]
        finally:
            conn.close()
