import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "hero_chess.db"


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS matches (
                game_id TEXT PRIMARY KEY,
                player_side TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                status TEXT NOT NULL,
                winner TEXT,
                total_moves INTEGER NOT NULL
            )
            """
        )
        conn.commit()


def record_match(game_id: str, player_side: str, difficulty: str, status: str, winner: str | None, total_moves: int) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO matches (game_id, player_side, difficulty, status, winner, total_moves)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (game_id, player_side, difficulty, status, winner, total_moves),
        )
        conn.commit()