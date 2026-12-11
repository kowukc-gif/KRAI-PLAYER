import unittest

import numpy as np

from krai_player.core.audio_visualizer import samples_to_spectrum


class AudioSpectrumTests(unittest.TestCase):
    def test_silence_produces_a_quiet_spectrum(self):
        bars = samples_to_spectrum(np.zeros(4096, dtype=np.float32))
        self.assertEqual(len(bars), 32)
        self.assertLess(max(bars), 0.02)

    def test_low_frequency_signal_is_stronger_in_bass_bands(self):
        sample_rate = 48000
        time_axis = np.arange(8192, dtype=np.float32) / sample_rate
        bass_tone = 0.7 * np.sin(2.0 * np.pi * 100.0 * time_axis)
        bars = samples_to_spectrum(bass_tone, sample_rate)
        self.assertEqual(len(bars), 32)
        self.assertGreater(max(bars[:10]), max(bars[20:]))

    def test_spectrum_values_are_bounded(self):
        rng = np.random.default_rng(42)
        bars = samples_to_spectrum(rng.normal(0.0, 0.2, 8192).astype(np.float32))
        self.assertEqual(len(bars), 32)
        self.assertTrue(all(0.0 <= value <= 1.0 for value in bars))


if __name__ == "__main__":
    unittest.main()
