"""Integration tests: rail_fence.py + file_processor.py working together on real files."""
import sys
import tempfile
import unittest
from pathlib import Path

# Allow importing the project modules from the parent folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from file_processor import process_file
from rail_fence import encrypt


class TestFileProcessing(unittest.TestCase):
    def setUp(self):
# Create a temporary directory before each test.
        self.tmp = tempfile.TemporaryDirectory()
# Create separate folders for source files and output files.
        self.src_dir = Path(self.tmp.name) / "src"
        self.out_dir = Path(self.tmp.name) / "out"
# Create both directories.
        self.src_dir.mkdir()
        self.out_dir.mkdir()

    def tearDown(self):
# Delete the temporary directory and all its contents after each test.
        self.tmp.cleanup()

    def _make(self, name, text):
# Create a file inside the source directory.
        p = self.src_dir / name
# Write the text to the file using UTF-8 encoding.
        p.write_bytes(text.encode("utf-8"))
        return p

    def test_encrypt_file_creates_expected_output(self):
        src = self._make("msg.txt", "WEAREDISCOVEREDFLEEATONCE")
        out = process_file(src, self.out_dir, 3, "Encrypt")
# Check that the output file has the expected name.
        self.assertEqual(out.name, "msg_encrypted.txt")
        self.assertEqual(out.read_text(encoding="utf-8"), "WECRLTEERDSOEEFEAOCAIVDEN")

    def test_original_file_is_not_modified(self):
        src = self._make("msg.txt", "Keep me safe")
        process_file(src, self.out_dir, 3, "Encrypt")
# Verify that the original file content remains unchanged.
        self.assertEqual(src.read_text(encoding="utf-8"), "Keep me safe")

    def test_encrypt_then_decrypt_roundtrip(self):
        original = "The quick brown fox jumps over the lazy dog. 0123456789"
        src = self._make("data.txt", original)
        enc = process_file(src, self.out_dir, 4, "Encrypt")
        dec = process_file(enc, self.out_dir, 4, "Decrypt")
# Verify that the decrypted content matches the original text.
        self.assertEqual(dec.read_text(encoding="utf-8"), original)

    def test_unicode_and_arabic_roundtrip(self):
        original = "مرحبا بالعالم - Rail Fence ✓ héllo"
        src = self._make("ar.txt", original)
        enc = process_file(src, self.out_dir, 3, "Encrypt")
        dec = process_file(enc, self.out_dir, 3, "Decrypt")
# Verify that all Arabic and special characters are preserved.
        self.assertEqual(dec.read_text(encoding="utf-8"), original)

    def test_existing_output_is_not_overwritten(self):
        src = self._make("msg.txt", "ABCDEFGHIJ")
        first = process_file(src, self.out_dir, 3, "Encrypt")
        second = process_file(src, self.out_dir, 3, "Encrypt")
        third = process_file(src, self.out_dir, 3, "Encrypt")
        self.assertEqual(first.name, "msg_encrypted.txt")
        self.assertEqual(second.name, "msg_encrypted_1.txt")
        self.assertEqual(third.name, "msg_encrypted_2.txt")

    def test_matches_direct_cipher_call(self):
        text = "Integration check between modules"
        src = self._make("m.txt", text)
        out = process_file(src, self.out_dir, 5, "Encrypt")
# Compare the file processing result with direct encryption.
        self.assertEqual(out.read_text(encoding="utf-8"), encrypt(text, 5))

    def test_empty_file(self):
        src = self._make("empty.txt", "")
        out = process_file(src, self.out_dir, 3, "Encrypt")
# Verify that the output file is also empty.
        self.assertEqual(out.read_text(encoding="utf-8"), "")

    def test_invalid_operation(self):
        src = self._make("msg.txt", "hello world")
# Verify that an unsupported operation raises a ValueError.
        with self.assertRaises(ValueError):
            process_file(src, self.out_dir, 3, "Hash")

    def test_invalid_key_stops_processing(self):
        src = self._make("msg.txt", "hello world")
# Verify that an invalid encryption key raises a ValueError.
        with self.assertRaises(ValueError):
            process_file(src, self.out_dir, 1, "Encrypt")
# Verify that no output file is created after the error.
        self.assertEqual(list(self.out_dir.iterdir()), [])

    def test_wrong_extension_rejected(self):
        p = self.src_dir / "msg.docx"
        p.write_text("hello")
# Verify that processing an unsupported file type raises a ValueError.
        with self.assertRaises(ValueError):
            process_file(p, self.out_dir, 3, "Encrypt")

    def test_missing_file_rejected(self):
# Verify that processing a non-existent file raises FileNotFoundError.
        with self.assertRaises(FileNotFoundError):
            process_file(self.src_dir / "nope.txt", self.out_dir, 3, "Encrypt")


if __name__ == "__main__":
    unittest.main()
