import tempfile
import unittest
from pathlib import Path

from app.infrastructure.file_storage import OutputStorage


class OutputStorageTest(unittest.TestCase):
    def test_resolves_existing_output_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            output_file = output_dir / "audio.mp3"
            output_file.write_bytes(b"test")
            storage = OutputStorage(output_dir)

            self.assertEqual(storage.resolve_output("audio.mp3"), output_file.resolve())

    def test_rejects_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            storage = OutputStorage(Path(temp_dir))

            with self.assertRaises(FileNotFoundError):
                storage.resolve_output("../audio.mp3")
