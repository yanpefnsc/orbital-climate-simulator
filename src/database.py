from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterable, Iterator

from src.drone import Drone


class DatabaseManager:
    """SQLite persistence layer for mission parameters and drone telemetry."""

    def __init__(self, db_path: str | Path = "orbital_climate.db") -> None:
        self.db_path = str(db_path)
        self._is_memory = self.db_path == ":memory:" or (
            self.db_path.startswith("file:") and "mode=memory" in self.db_path
        )
        self._memory_conn: sqlite3.Connection | None = None
        self._init_db()

    def _open_connection(self) -> sqlite3.Connection:
        use_uri = self.db_path.startswith("file:")
        conn = sqlite3.connect(self.db_path, uri=use_uri)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        if self._is_memory:
            if self._memory_conn is None:
                self._memory_conn = self._open_connection()
            with self._memory_conn:
                yield self._memory_conn
            return

        conn = self._open_connection()
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def close(self) -> None:
        """Close the persistent connection when using an in-memory SQLite database."""
        if self._memory_conn is not None:
            self._memory_conn.close()
            self._memory_conn = None

    def __enter__(self) -> DatabaseManager:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def _init_db(self) -> None:
        with self._connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS missions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target_region TEXT NOT NULL,
                    area_sq_km REAL NOT NULL,
                    desired_reduction REAL NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS telemetry (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mission_id INTEGER NOT NULL,
                    drone_id INTEGER NOT NULL,
                    pos_x REAL NOT NULL,
                    pos_y REAL NOT NULL,
                    fuel_pct REAL NOT NULL,
                    dispensed_kg REAL NOT NULL,
                    status TEXT NOT NULL,
                    FOREIGN KEY (mission_id) REFERENCES missions (id) ON DELETE CASCADE
                )
                """
            )

    def save_mission(self, target_region: str, area_sq_km: float, desired_reduction: float) -> int:
        with self._connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO missions (target_region, area_sq_km, desired_reduction)
                VALUES (?, ?, ?)
                """,
                (target_region, area_sq_km, desired_reduction),
            )
            return int(cursor.lastrowid)

    def save_telemetry(self, mission_id: int, drones: Iterable[Drone]) -> None:
        rows = []
        for drone in drones:
            d = drone.get_dict()
            rows.append(
                (
                    mission_id,
                    d["drone_id"],
                    d["x"],
                    d["y"],
                    d["fuel_pct"],
                    d["dispensed_kg"],
                    d["status"],
                )
            )
        if not rows:
            return
        with self._connection() as conn:
            conn.executemany(
                """
                INSERT INTO telemetry (mission_id, drone_id, pos_x, pos_y, fuel_pct, dispensed_kg, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )

    def get_latest_telemetry(self, mission_id: int) -> list[tuple[int, float, float, float, float, str]]:
        with self._connection() as conn:
            cursor = conn.execute(
                """
                SELECT drone_id, pos_x, pos_y, fuel_pct, dispensed_kg, status
                FROM telemetry
                WHERE id IN (
                    SELECT MAX(id)
                    FROM telemetry
                    WHERE mission_id = ?
                    GROUP BY drone_id
                )
                ORDER BY drone_id ASC
                """,
                (mission_id,),
            )
            return cursor.fetchall()
