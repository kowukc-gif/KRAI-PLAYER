import sqlite3
import tempfile
import unittest
from pathlib import Path

from krai_player.core.database import MediaDatabase


class MediaFavoritesTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.temp_dir.name) / "library.db")
        self.db = MediaDatabase(self.db_path)

    def tearDown(self):
        self.db.conn.close()
        self.temp_dir.cleanup()

    def _add_media(self, name="sample.mp3"):
        return self.db.upsert_media({
            "file_path": str(Path(self.temp_dir.name) / name),
            "media_type": "audio",
            "title": Path(name).stem,
            "artist": "Test Artist",
            "album": "Test Album",
            "duration_ms": 120000,
        })

    def test_favorite_toggle_and_filter(self):
        self._add_media("first.mp3")
        self._add_media("second.mp3")

        first_path = str(Path(self.temp_dir.name) / "first.mp3")
        self.db.set_favorite(first_path, True)

        self.assertEqual([item["title"] for item in self.db.get_favorite_media()], ["first"])
        self.assertEqual(
            [item["title"] for item in self.db.get_all_media(favorites_only=True)],
            ["first"],
        )

        self.db.set_favorite(first_path, False)
        self.assertEqual(self.db.get_favorite_media(), [])

    def test_favorites_survive_database_reopen(self):
        self._add_media("saved.mp3")
        saved_path = str(Path(self.temp_dir.name) / "saved.mp3")
        self.db.set_favorite(saved_path, True)
        self.db.conn.close()

        reopened = MediaDatabase(self.db_path)
        try:
            self.assertEqual(len(reopened.get_favorite_media()), 1)
        finally:
            reopened.conn.close()

    def test_legacy_database_migration_preserves_rows(self):
        legacy_path = str(Path(self.temp_dir.name) / "legacy.db")
        conn = sqlite3.connect(legacy_path)
        conn.execute("""
            CREATE TABLE media_items (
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
            )
        """)
        conn.execute(
            "INSERT INTO media_items (file_path, media_type, title) VALUES (?, ?, ?)",
            ("legacy.mp3", "audio", "Legacy track"),
        )
        conn.commit()
        conn.close()

        migrated = MediaDatabase(legacy_path)
        try:
            columns = {row["name"] for row in migrated.conn.execute("PRAGMA table_info(media_items)")}
            self.assertIn("is_favorite", columns)
            self.assertEqual(migrated.get_media_by_path("legacy.mp3")["title"], "Legacy track")
            migrated.set_favorite("legacy.mp3", True)
            self.assertEqual(len(migrated.get_favorite_media()), 1)
        finally:
            migrated.conn.close()


if __name__ == "__main__":
    unittest.main()
