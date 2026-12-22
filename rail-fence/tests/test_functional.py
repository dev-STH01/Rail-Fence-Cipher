"""Functional (black-box) tests: check requirements as the user would see them, without looking at how the code is written."""
import sys
import tempfile
import unittest
from pathlib import Path

# Allow importing the project modules from the parent folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rail_fence import encrypt, decrypt
from file_processor import process_file


class TestRequirements(unittest.TestCase):
    def test_FR1_encrypt_known_example(self):
        """FR1: the system encrypts text using the rail fence cipher."""
        self.assertEqual(encrypt("HELLOWORLD", 3), "HOLELWRDLO")

    def test_FR2_decrypt_restores_original(self):
        """FR2: decrypting an encrypted text gives back the original."""
        for rails in range(2, 11):
            text = "Attack at dawn, bring 3 horses!"
            self.assertEqual(decrypt(encrypt(text, rails), rails), text)

    def test_FR3_key_range_2_to_20(self):
        """FR3: the key must be an integer between 2 and 20."""
        text = "A" * 50
        for correct in (2, 20):
            encrypt(text, correct)
        for wrong in (1, 21, "x"):
            with self.assertRaises(ValueError):
                encrypt(text, wrong)

    def test_FR4_only_txt_files_accepted(self):
        """FR4: only .txt files can be processed."""
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            bad = d / "photo.png"
            bad.write_bytes(b"\x89PNG")
            with self.assertRaises(ValueError):
                process_file(bad, d, 3, "Encrypt")

    def test_FR5_file_larger_than_5MB_rejected(self):
        """FR5: files larger than 5 MB are rejected."""
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            big = d / "big.txt"
            big.write_bytes(b"a" * (5 * 1024 * 1024 + 1024))
            with self.assertRaises(ValueError):
                process_file(big, d, 3, "Encrypt")

    def test_FR6_output_is_new_file(self):
        """FR6: results are saved to a new file, never overwriting an existing one."""
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            src = d / "a.txt"
            src.write_text("secret message here", encoding="utf-8")
            o1 = process_file(src, d, 3, "Encrypt")
            o2 = process_file(src, d, 3, "Encrypt")
            self.assertNotEqual(o1, o2)
            self.assertTrue(o1.exists() and o2.exists())

    def test_FR7_encryption_changes_text(self):
        """FR7: for normal text the ciphertext differs from the plaintext."""
        text = "This is a normal sentence."
        self.assertNotEqual(encrypt(text, 3), text)

    def test_FR8_same_length_and_characters(self):
        """FR8: encryption is a permutation: same characters, same length."""
        text = "Permutation test 2026 !@#"
        c = encrypt(text, 4)
        self.assertEqual(len(c), len(text))
        self.assertEqual(sorted(c), sorted(text))


if __name__ == "__main__":
    unittest.main()
