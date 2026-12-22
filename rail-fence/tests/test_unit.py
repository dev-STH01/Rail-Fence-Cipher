"""Unit tests: each function in rail_fence.py and file_processor.py in isolation."""
import sys
import tempfile
import unittest
from pathlib import Path

# Allow importing the project modules from the parent folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rail_fence import validate_key, encrypt, decrypt
from file_processor import validate_file_security

# This class checks whether the encryption key is valid.
class TestValidateKey(unittest.TestCase):
# Test valid keys within the allowed range.
    def test_valid_keys(self):
        for k in (2, 3, 10, 20):
            self.assertEqual(validate_key(k), int(k))

# Test keys that are smaller than the minimum allowed value.
    def test_too_small(self):
        for k in (1, 0, -3):
            with self.assertRaises(ValueError):
                validate_key(k)

# Test a key that is greater than the maximum allowed value.
    def test_too_large(self):
        with self.assertRaises(ValueError):
            validate_key(21)

# Test inputs that are not valid numeric keys.
    def test_not_a_number(self):
        for k in ("abc", "", None, "3.5"):
            with self.assertRaises(ValueError):
                validate_key(k)

                
# This class checks the encryption process.
class TestEncrypt(unittest.TestCase):
# Test encryption using a known example with an expected result.
    def test_known_vector(self):
        self.assertEqual(encrypt("WEAREDISCOVEREDFLEEATONCE", 3), "WECRLTEERDSOEEFEAOCAIVDEN")

# Test that encrypting an empty string returns an empty string.
    def test_empty_text(self):
        self.assertEqual(encrypt("", 3), "")

# Test that encryption returns the original text when the number of rails is equal to or greater than the text length.
    def test_rails_not_less_than_length_returns_same(self):
        self.assertEqual(encrypt("ABC", 3), "ABC")
        self.assertEqual(encrypt("AB", 5), "AB")

# Test that encryption preserves spaces, numbers, and special characters.
    def test_keeps_spaces_and_symbols(self):
        text = "Hello, World! 123"
        self.assertEqual(sorted(encrypt(text, 3)), sorted(text))

# Test that encrypt() rejects non-string input.
    def test_non_string_text(self):
        with self.assertRaises(TypeError):
            encrypt(12345, 3)


# This class checks the decryption process.
class TestDecrypt(unittest.TestCase):
# Test decryption using a known encrypted example.
    def test_known_vector(self):
        self.assertEqual(decrypt("WECRLTEERDSOEEFEAOCAIVDEN", 3), "WEAREDISCOVEREDFLEEATONCE")

# Test that decrypting an empty string returns an empty string.
    def test_empty_text(self):
        self.assertEqual(decrypt("", 4), "")

# Test that decryption returns the original text when the number of rails is equal to or greater than the text length.
    def test_rails_not_less_than_length_returns_same(self):
        self.assertEqual(decrypt("ABC", 3), "ABC")

# Test that decrypt() rejects non-string input.
    def test_non_string_text(self):
        with self.assertRaises(TypeError):
            decrypt(None, 3)


# This class checks the validate_file_security() function.
class TestValidateFileSecurity(unittest.TestCase):
# Run before each test to create a temporary directory.
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

# Run after each test to remove the temporary directory and its files.
    def tearDown(self):
        self.tmp.cleanup()

# Test that a valid txt file is accepted.
    def test_valid_txt_file(self):
        f = self.dir / "a.txt"
        f.write_text("hello")
        self.assertTrue(validate_file_security(f))

# Test that a file that does not exist is rejected.
    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            validate_file_security(self.dir / "missing.txt")

# Test that a directory is rejected even if its name ends with .txt.
    def test_directory_is_rejected(self):
        d = self.dir / "folder.txt"
        d.mkdir()
        with self.assertRaises(ValueError):
            validate_file_security(d)

# Test that files with unsupported extensions are rejected.
    def test_wrong_extension(self):
        f = self.dir / "a.pdf"
        f.write_text("x")
        with self.assertRaises(ValueError):
            validate_file_security(f)

# Test that uppercase TXT extensions are accepted.
    def test_uppercase_extension_allowed(self):
        f = self.dir / "A.TXT"
        f.write_text("x")
        self.assertTrue(validate_file_security(f))

# Test that files exceeding the maximum allowed size are rejected.
    def test_file_too_large(self):
        f = self.dir / "big.txt"
        f.write_bytes(b"a" * (2 * 1024 * 1024))
        with self.assertRaises(ValueError):
            validate_file_security(f, max_size=1)

# Test that an invalid maximum file size is rejected.
    def test_invalid_max_size(self):
        f = self.dir / "a.txt"
        f.write_text("x")
        with self.assertRaises(ValueError):
            validate_file_security(f, max_size=0)


if __name__ == "__main__":
    unittest.main()
