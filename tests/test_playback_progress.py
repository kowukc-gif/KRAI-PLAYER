import os
import tempfile
import unittest

from krai_player.core.database import MediaDatabase


class PlaybackProgressTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = MediaDatabase(os.path.join(self.temp_dir.name, "library.db"))

    def tearDown(self):
        self.db.conn.close()
        self.temp_dir.cleanup()

    def _add_media(self, filename, media_type):
        path = os.path.join(self.temp_dir.name, filename)
        self.db.upsert_media({
            "file_path": path,
            "media_type": media_type,
            "title": filename,
        })
        return path

    def test_audio_position_is_persisted(self):
        path = self._add_media("track.mp3", "audio")
        self.db.update_playback_progress(path, 42_000, 180_000)
        item = self.db.get_media_by_path(path)
        self.assertEqual(item["last_position_ms"], 42_000)

    def test_video_position_is_persisted(self):
        path = self._add_media("movie.mp4", "video")
        self.db.update_playback_progress(path, 125_000, 900_000)
        item = self.db.get_media_by_path(path)
        self.assertEqual(item["last_position_ms"], 125_000)

    def test_completed_media_does_not_resume_near_end(self):
        path = self._add_media("finished.mp3", "audio")
        self.db.update_playback_progress(path, 178_000, 180_000)
        item = self.db.get_media_by_path(path)
        self.assertEqual(item["last_position_ms"], 0)

    def test_position_survives_database_reopen(self):
        path = self._add_media("resume.mp3", "audio")
        self.db.update_playback_progress(path, 67_000, 180_000)
        db_path = self.db.db_path
        self.db.conn.close()
        self.db = MediaDatabase(db_path)
        item = self.db.get_media_by_path(path)
        self.assertEqual(item["last_position_ms"], 67_000)

    def test_resume_setting_is_enabled_by_default(self):
        self.assertEqual(self.db.get_setting("resume_playback"), "1")


if __name__ == "__main__":
    unittest.main()
