"""The same evidence must verify on Windows and POSIX without rehashing references."""
from pathlib import Path, PurePosixPath, PureWindowsPath
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import integrity


class IntegrityTests(unittest.TestCase):
    def test_both_path_flavors_produce_the_saved_manifest(self):
        expected = (integrity.ROOT/"evidence.sha256").read_text(encoding="ascii")
        rows = [line.split("  ", 1) for line in expected.splitlines()]
        for path_type in (PureWindowsPath, PurePosixPath):
            with self.subTest(path_type=path_type):
                entries = [(path_type(name), integrity.file_hash(integrity.ROOT/name))
                           for _, name in reversed(rows)]
                self.assertEqual(integrity.manifest_text(entries), expected)

    def test_existing_windows_checkout_and_real_edit(self):
        with TemporaryDirectory() as tmp, patch.object(integrity, "ROOT", Path(tmp)):
            root = Path(tmp)
            (root/"extension").mkdir()
            for name in ("DESIGN.md", "PROTOCOL.md", "requirements.txt"):
                (root/name).write_bytes(b"one\ntwo\n")
            forecasts = root/"extension"/"forecasts.csv"
            forecasts.write_bytes(b"month,value\n2013-01,157\n")
            (root/"extension"/"forecast.sha256").write_bytes(
                (integrity.file_hash(forecasts)+"  forecasts.csv\n").encode("ascii"))
            (root/"evidence.sha256").write_bytes(integrity.fingerprint().encode("ascii"))
            for file in root.rglob("*"):
                if file.is_file():
                    file.write_bytes(file.read_bytes().replace(b"\n", b"\r\n"))
            integrity.check()
            forecasts.write_bytes(b"month,value\r\n2013-01,158\r\n")
            with self.assertRaisesRegex(ValueError, "extension/forecasts.csv"):
                integrity.check()
            forecasts.unlink()
            with self.assertRaisesRegex(ValueError, "extension/forecasts.csv"):
                integrity.check()
