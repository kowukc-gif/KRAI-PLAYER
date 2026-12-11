import os
import tempfile
import unittest
from pathlib import Path

from krai_player.core.database import MediaDatabase


class MissingMediaSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = MediaDatabase(str(Path(self.temp_dir.name) / "library.db"))

    def tearDown(self):
        self.db.conn.close()
        self.temp_dir.cleanup()

    def test_rescan_does_not_delete_missing_media_or_playlist_entries(self):
        media_path = str(Path(self.temp_dir.name) / "external-drive" / "track.mp3")
        media_id = self.db.upsert_media({
            "file_path": media_path,
            "media_type": "audio",
            "title": "Keep my track",
        })
        playlist_id = self.db.create_playlist("Favorites")
        self.db.add_to_playlist(playlist_id, media_id)

        missing_count = self.db.prune_missing_files()

        self.assertEqual(missing_count, 1)
        self.assertIsNotNone(self.db.get_media_by_path(media_path))
        self.assertEqual(len(self.db.get_playlist_items(playlist_id)), 1)

    def test_existing_media_is_not_counted_as_missing(self):
        media_path = Path(self.temp_dir.name) / "present.mp3"
        media_path.write_bytes(b"test")
        self.db.upsert_media({
            "file_path": str(media_path),
            "media_type": "audio",
            "title": "Present",
        })

        self.assertEqual(self.db.prune_missing_files(), 0)


if __name__ == "__main__":
    unittest.main()
