"""Performance tests: speed on large inputs. Limits are generous so the testsdo not fail on slower laptops; adjust LIMIT_* if needed."""
import sys
import tempfile
import time
import unittest
from pathlib import Path

# Allow importing the project modules from the parent folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rail_fence import encrypt, decrypt
from file_processor import process_file

# Set the maximum allowed time for processing 100,000 characters (2 seconds).
LIMIT_100K = 2.0  
# Set the maximum allowed time for processing a file of approximately 1 MB (15 seconds).   
LIMIT_1MB = 15.0    


# Define a helper function to measure how long another function takes to execute.
def timed(func, *args):
# Record the starting time.
    start = time.perf_counter()
# Execute the given function with its arguments and store the result.
    result = func(*args)
# Return the function result and the elapsed time in seconds.
    return result, time.perf_counter() - start


# Create a test class for performance testing.
class TestPerformance(unittest.TestCase):
# Test encryption and decryption speed with 100,000 characters.
    def test_encrypt_decrypt_100k_chars(self):
        text = "abcdefghij" * 10_000
# Measure the time required to encrypt the text using 5 rails.
        cipher, t_enc = timed(encrypt, text, 5)
# Measure the time required to decrypt the encrypted text using 5 rails.
        plain, t_dec = timed(decrypt, cipher, 5)
        print(f"\n  100k chars -> encrypt {t_enc:.3f}s | decrypt {t_dec:.3f}s")
        self.assertEqual(plain, text)
        self.assertLess(t_enc, LIMIT_100K)
        self.assertLess(t_dec, LIMIT_100K)

# Test encryption speed using different key sizes (number of rails).
    def test_different_key_sizes(self):
        text = "The quick brown fox " * 5_000   # 100k chars
        for rails in (2, 5, 10, 20):
            _, t = timed(encrypt, text, rails)
            print(f"\n  key={rails:>2} -> {t:.3f}s")
            self.assertLess(t, LIMIT_100K)

# Test the time required to encrypt a file of approximately 1 MB.
    def test_one_megabyte_file(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            src = d / "big.txt"
            src.write_text("abcdefghij" * 100_000, encoding="utf-8")   # ~1 MB
            _, t = timed(process_file, src, d, 5, "Encrypt")
            print(f"\n  1 MB file encrypt -> {t:.3f}s")
            self.assertLess(t, LIMIT_1MB)

# Test performance when processing 200 small text files.
    def test_many_small_files(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            out = d / "out"
            out.mkdir()
            start = time.perf_counter()
            for i in range(200):
                f = d / f"f{i}.txt"
                f.write_text("Small file number %d" % i, encoding="utf-8")
                process_file(f, out, 3, "Encrypt")
            t = time.perf_counter() - start
            print(f"\n  200 small files -> {t:.3f}s")
            self.assertLess(t, 10.0)


if __name__ == "__main__":
    unittest.main()
