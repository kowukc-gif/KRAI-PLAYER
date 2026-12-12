import os
import sqlite3
import json
import time
from pathlib import Path


def get_app_data_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    app_dir = Path(base) / "KRAI_PLAYER"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "covers").mkdir(parents=True, exist_ok=True)
    return app_dir


class MediaDatabase:
    def __init__(self, db_path: str | None = None):
        if db_path is None:
            db_path = str(get_app_data_dir() / "krai_library.db")
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        cur = self.conn.cursor()
        cur.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA foreign_keys=ON;

        CREATE TABLE IF NOT EXISTS media_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path TEXT UNIQUE NOT NULL,
            media_type TEXT NOT NULL CHECK(media_type IN ('video', 'audio')),
            title TEXT NOT NULL,
            artist TEXT DEFAULT 'Неизвестный исполнитель',
            album TEXT DEFAULT 'Без альбома',
            duration_ms INTEGER DEFAULT 0,
            resolution TEXT DEFAULT '',
            codec TEXT DEFAULT '',
            bitrate INTEGER DEFAULT 0,
            file_size INTEGER DEFAULT 0,
            poster_path TEXT DEFAULT '',
            last_position_ms INTEGER DEFAULT 0,
            play_count INTEGER DEFAULT 0,
            last_played_at REAL DEFAULT 0,
            added_at REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS watched_folders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folder_path TEXT UNIQUE NOT NULL,
            added_at REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS playlists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            cover_path TEXT DEFAULT '',
            created_at REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS playlist_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            playlist_id INTEGER NOT NULL,
            media_id INTEGER NOT NULL,
            position INTEGER DEFAULT 0,
            FOREIGN KEY(playlist_id) REFERENCES playlists(id) ON DELETE CASCADE,
            FOREIGN KEY(media_id) REFERENCES media_items(id) ON DELETE CASCADE,
            UNIQUE(playlist_id, media_id)
        );

        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        """)
        # Additive migration: older user databases keep all existing media and settings.
        media_columns = {row["name"] for row in self.conn.execute("PRAGMA table_info(media_items)").fetchall()}
        if "is_favorite" not in media_columns:
            self.conn.execute("ALTER TABLE media_items ADD COLUMN is_favorite INTEGER NOT NULL DEFAULT 0")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_media_favorite ON media_items(is_favorite, title COLLATE NOCASE)")
        self.conn.commit()
        self._seed_defaults()

    def _seed_defaults(self):
        defaults = {
            "volume": "80",
            "muted": "0",
            "playback_rate": "1.0",
            "shuffle": "0",
            "repeat_mode": "off",  # off, all, one
            "eq_preset": "Flat",
            "eq_preamp": "0.0",
            "eq_bands": json.dumps([0.0] * 10),
            "ui_scale": "1.0",
            "auto_scan_on_start": "1",
            "resume_playback": "1",
            "visualizer_enabled": "1",
        }
        cur = self.conn.cursor()
        for k, v in defaults.items():
            cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
        self.conn.commit()

    # --- Settings ---
    def get_setting(self, key: str, default: str = "") -> str:
        cur = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cur.fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str):
        self.conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, str(value)),
        )
        self.conn.commit()

    # --- Watched Folders ---
    def add_watched_folder(self, folder_path: str):
        norm = os.path.normpath(folder_path)
        self.conn.execute(
            "INSERT OR IGNORE INTO watched_folders (folder_path, added_at) VALUES (?, ?)",
            (norm, time.time()),
        )
        self.conn.commit()

    def remove_watched_folder(self, folder_path: str):
        norm = os.path.normpath(folder_path)
        self.conn.execute("DELETE FROM watched_folders WHERE folder_path = ?", (norm,))
        self.conn.commit()

    def get_watched_folders(self) -> list[str]:
        cur = self.conn.execute("SELECT folder_path FROM watched_folders ORDER BY added_at DESC")
        return [r["folder_path"] for r in cur.fetchall()]

    # --- Media Items ---
    def upsert_media(self, item: dict) -> int:
        norm_path = os.path.normpath(item["file_path"])
        now = time.time()
        cur = self.conn.cursor()
        cur.execute("SELECT id, poster_path FROM media_items WHERE file_path = ?", (norm_path,))
        existing = cur.fetchone()
        if existing:
            poster = existing["poster_path"] or item.get("poster_path", "")
            cur.execute("""
                UPDATE media_items SET
                    media_type = ?,
                    title = ?,
                    artist = ?,
                    album = ?,
                    duration_ms = CASE WHEN ? > 0 THEN ? ELSE duration_ms END,
                    resolution = CASE WHEN ? != '' THEN ? ELSE resolution END,
                    codec = CASE WHEN ? != '' THEN ? ELSE codec END,
                    bitrate = CASE WHEN ? > 0 THEN ? ELSE bitrate END,
                    file_size = ?,
                    poster_path = ?
                WHERE id = ?
            """, (
                item["media_type"],
                item["title"],
                item.get("artist", "Неизвестный исполнитель"),
                item.get("album", "Без альбома"),
                item.get("duration_ms", 0), item.get("duration_ms", 0),
                item.get("resolution", ""), item.get("resolution", ""),
                item.get("codec", ""), item.get("codec", ""),
                item.get("bitrate", 0), item.get("bitrate", 0),
                item.get("file_size", 0),
                poster,
                existing["id"],
            ))
            self.conn.commit()
            return existing["id"]
        else:
            cur.execute("""
                INSERT INTO media_items (
                    file_path, media_type, title, artist, album,
                    duration_ms, resolution, codec, bitrate, file_size,
                    poster_path, added_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                norm_path,
                item["media_type"],
                item["title"],
                item.get("artist", "Неизвестный исполнитель"),
                item.get("album", "Без альбома"),
                item.get("duration_ms", 0),
                item.get("resolution", ""),
                item.get("codec", ""),
                item.get("bitrate", 0),
                item.get("file_size", 0),
                item.get("poster_path", ""),
                now,
            ))
            self.conn.commit()
            return cur.lastrowid

    def get_media_by_path(self, file_path: str) -> dict | None:
        norm_path = os.path.normpath(file_path)
        cur = self.conn.execute("SELECT * FROM media_items WHERE file_path = ?", (norm_path,))
        row = cur.fetchone()
        return dict(row) if row else None

    def get_media_by_id(self, media_id: int) -> dict | None:
        cur = self.conn.execute("SELECT * FROM media_items WHERE id = ?", (media_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def get_all_media(
        self,
        media_type: str | None = None,
        search: str = "",
        sort_by: str = "added_at_desc",
        favorites_only: bool = False,
    ) -> list[dict]:
        query = "SELECT * FROM media_items WHERE 1=1"
        params: list = []
        if media_type in ("video", "audio"):
            query += " AND media_type = ?"
            params.append(media_type)
        if search.strip():
            like = f"%{search.strip()}%"
            query += " AND (title LIKE ? OR artist LIKE ? OR album LIKE ? OR file_path LIKE ?)"
            params.extend([like, like, like, like])
        if favorites_only:
            query += " AND is_favorite = 1"

        order_map = {
            "added_at_desc": "added_at DESC, title COLLATE NOCASE ASC",
            "added_at_asc": "added_at ASC, title COLLATE NOCASE ASC",
            "title_asc": "title COLLATE NOCASE ASC, artist COLLATE NOCASE ASC",
            "title_desc": "title COLLATE NOCASE DESC, artist COLLATE NOCASE ASC",
            "artist_asc": "artist COLLATE NOCASE ASC, title COLLATE NOCASE ASC",
            "artist_desc": "artist COLLATE NOCASE DESC, title COLLATE NOCASE ASC",
            "duration_desc": "duration_ms DESC, title COLLATE NOCASE ASC",
            "recent_desc": "last_played_at DESC, title COLLATE NOCASE ASC",
        }
        query += f" ORDER BY {order_map.get(sort_by, 'added_at DESC')}"
        cur = self.conn.execute(query, params)
        return [dict(r) for r in cur.fetchall()]

    def set_favorite(self, file_path: str, is_favorite: bool):
        norm_path = os.path.normpath(file_path)
        self.conn.execute(
            "UPDATE media_items SET is_favorite = ? WHERE file_path = ?",
            (1 if is_favorite else 0, norm_path),
        )
        self.conn.commit()

    def get_favorite_media(self, limit: int | None = None) -> list[dict]:
        query = "SELECT * FROM media_items WHERE is_favorite = 1 ORDER BY title COLLATE NOCASE ASC"
        params = ()
        if limit is not None:
            query += " LIMIT ?"
            params = (max(0, int(limit)),)
        return [dict(row) for row in self.conn.execute(query, params).fetchall()]

    def get_recent_media(self, limit: int = 12) -> list[dict]:
        cur = self.conn.execute(
            "SELECT * FROM media_items WHERE last_played_at > 0 ORDER BY last_played_at DESC LIMIT ?",
            (limit,),
        )
        return [dict(r) for r in cur.fetchall()]

    def update_playback_progress(self, file_path: str, position_ms: int, duration_ms: int = 0):
        norm_path = os.path.normpath(file_path)
        # If within 5 seconds of end, reset resume position to 0
        if duration_ms > 15000 and position_ms >= duration_ms - 5000:
            position_ms = 0
        self.conn.execute(
            """
            UPDATE media_items
            SET last_position_ms = ?,
                duration_ms = CASE WHEN ? > 0 THEN ? ELSE duration_ms END
            WHERE file_path = ?
            """,
            (max(0, int(position_ms)), int(duration_ms), int(duration_ms), norm_path),
        )
        self.conn.commit()

    def clear_playback_positions(self, media_type: str):
        if media_type not in ("video", "audio"):
            return
        self.conn.execute(
            "UPDATE media_items SET last_position_ms = 0 WHERE media_type = ?",
            (media_type,),
        )
        self.conn.commit()

    def mark_played(self, file_path: str):
        norm_path = os.path.normpath(file_path)
        self.conn.execute(
            "UPDATE media_items SET play_count = play_count + 1, last_played_at = ? WHERE file_path = ?",
            (time.time(), norm_path),
        )
        self.conn.commit()

    def update_poster(self, media_id: int, poster_path: str):
        self.conn.execute("UPDATE media_items SET poster_path = ? WHERE id = ?", (poster_path, media_id))
        self.conn.commit()

    def delete_media(self, media_id: int):
        self.conn.execute("DELETE FROM media_items WHERE id = ?", (media_id,))
        self.conn.commit()

    def prune_missing_files(self) -> int:
        """Count missing media without deleting library records or playlist history.

        Files may be temporarily offline (external drives, network shares, renamed
        folders). Deleting their rows here would cascade-delete playlist entries
        and permanently lose favorites and playback history.
        """
        cur = self.conn.execute("SELECT file_path FROM media_items")
        return sum(1 for row in cur.fetchall() if not os.path.exists(row["file_path"]))

    # --- Playlists ---
    def create_playlist(self, name: str) -> int:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO playlists (name, created_at) VALUES (?, ?)",
            (name.strip(), time.time()),
        )
        self.conn.commit()
        return cur.lastrowid

    def rename_playlist(self, playlist_id: int, new_name: str):
        self.conn.execute("UPDATE playlists SET name = ? WHERE id = ?", (new_name.strip(), playlist_id))
        self.conn.commit()

    def delete_playlist(self, playlist_id: int):
        self.conn.execute("DELETE FROM playlists WHERE id = ?", (playlist_id,))
        self.conn.commit()

    def get_playlists(self) -> list[dict]:
        cur = self.conn.execute("""
            SELECT p.*, COUNT(pi.id) AS track_count
            FROM playlists p
            LEFT JOIN playlist_items pi ON p.id = pi.playlist_id
            GROUP BY p.id
            ORDER BY p.created_at DESC
        """)
        return [dict(r) for r in cur.fetchall()]

    def add_to_playlist(self, playlist_id: int, media_id: int):
        cur = self.conn.execute(
            "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM playlist_items WHERE playlist_id = ?",
            (playlist_id,),
        )
        next_pos = cur.fetchone()["next_pos"]
        self.conn.execute(
            "INSERT OR IGNORE INTO playlist_items (playlist_id, media_id, position) VALUES (?, ?, ?)",
            (playlist_id, media_id, next_pos),
        )
        self.conn.commit()

    def remove_from_playlist(self, playlist_id: int, media_id: int):
        self.conn.execute(
            "DELETE FROM playlist_items WHERE playlist_id = ? AND media_id = ?",
            (playlist_id, media_id),
        )
        self.conn.commit()

    def get_playlist_items(self, playlist_id: int) -> list[dict]:
        cur = self.conn.execute("""
            SELECT m.*
            FROM media_items m
            JOIN playlist_items pi ON m.id = pi.media_id
            WHERE pi.playlist_id = ?
            ORDER BY pi.position ASC
        """, (playlist_id,))
        return [dict(r) for r in cur.fetchall()]
