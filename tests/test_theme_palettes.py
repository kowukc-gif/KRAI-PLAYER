import unittest

from krai_player.ui.theme import (
    THEME_NAMES,
    THEME_PALETTES,
    get_theme_palette,
    get_theme_stylesheet,
    normalize_theme_name,
)


class ThemePaletteTests(unittest.TestCase):
    def test_exactly_five_public_color_themes_are_available(self):
        self.assertEqual(
            set(THEME_NAMES),
            {"silver_glass", "blue_glass", "purple_glass", "red_glass", "emerald_glass"},
        )
        self.assertEqual(set(THEME_PALETTES), set(THEME_NAMES))

    def test_every_theme_has_readable_accent_tokens(self):
        for theme_name in THEME_NAMES:
            with self.subTest(theme=theme_name):
                palette = get_theme_palette(theme_name)
                self.assertTrue(palette["accent"].startswith("#"))
                self.assertTrue(palette["accent_bright"].startswith("#"))
                self.assertTrue(palette["accent_deep"].startswith("#"))

    def test_each_theme_builds_a_complete_stylesheet(self):
        for theme_name in THEME_NAMES:
            with self.subTest(theme=theme_name):
                stylesheet = get_theme_stylesheet(theme_name)
                self.assertIn("QMainWindow", stylesheet)
                self.assertIn('QPushButton[class="PlayHeroBtn"]', stylesheet)
                self.assertIn("QSlider::handle:horizontal", stylesheet)
                self.assertIn(get_theme_palette(theme_name)["accent"], stylesheet)

    def test_legacy_theme_ids_are_mapped_without_breaking_saved_settings(self):
        self.assertEqual(normalize_theme_name("black_neon"), "silver_glass")
        self.assertEqual(normalize_theme_name("ocean_neon"), "blue_glass")
        self.assertEqual(normalize_theme_name("crimson_neon"), "red_glass")
        self.assertEqual(normalize_theme_name("unknown-theme"), "silver_glass")


if __name__ == "__main__":
    unittest.main()
