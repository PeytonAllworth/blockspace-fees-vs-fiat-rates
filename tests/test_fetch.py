"""Test cache behavior without contacting any external service."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch
from src.utils.fetch import fetch_with_fallback


class TestFetch(unittest.TestCase):
    def test_no_data_raises_and_stale_cache_is_labeled(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with patch("src.utils.fetch.get_raw_path", side_effect=lambda name: root/name), \
                 patch("src.utils.fetch.get_cache_path", side_effect=lambda name: root/name), \
                 patch("src.utils.fetch.urlopen", side_effect=OSError("offline")), \
                 patch("src.utils.fetch.RETRY_COUNT", 0):
                with self.assertRaises(RuntimeError):
                    fetch_with_fallback("https://example.invalid", "raw.json", "cache.json")
                cache = root/"cache.json"
                cache.write_text('{"values":[]}')
                os.utime(cache, (time.time()-7*86400, time.time()-7*86400))
                actual, status = fetch_with_fallback("https://example.invalid", "raw.json", "cache.json")
                self.assertEqual(actual, cache)
                self.assertEqual(status, "stale_cache")
                cache.touch()
                actual, status = fetch_with_fallback("https://example.invalid", "raw.json", "cache.json")
                self.assertEqual(status, "cache")


if __name__ == "__main__":
    unittest.main()
