import os
from pathlib import Path
from rail_fence import encrypt, decrypt, validate_key


# Input Validation
def validate_file_security(file_path: Path, max_size: int = 5):
    if not file_path.exists():
        raise FileNotFoundError(f"The file does not exist: {file_path.name}")

    if not file_path.is_file():
        raise ValueError("The selected path is not a file.")

    if file_path.suffix.lower() != ".txt":
        raise ValueError("Only .txt files are allowed.")

    if max_size <= 0:
        raise ValueError("Maximum file size must be positive.")

    file_size_mb = file_path.stat().st_size / (1024 * 1024)

    if file_size_mb > max_size:
        raise ValueError(
            f"File is too large ({file_size_mb:.1f} MB).\n"
            f"The maximum allowed size is {max_size} MB."
        )
    return True


# Input Confinement
def validate_input_text(text: str):
    if not isinstance(text, str):
        raise TypeError("Input must be text.")

    if not text.strip():
        raise ValueError("The input file is empty.")

    if "\x00" in text:
        raise ValueError("Null characters are not allowed.")
    return True


# Defensive Programming
def validate_file_encoding(file_content: bytes):
    try:
        text = file_content.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("The file must contain valid UTF-8 text.")

    validate_input_text(text)
    return text


# Least Privilege
def validate_file_permissions(source: Path, destination_dir: Path):
    if not os.access(source, os.R_OK):
        raise PermissionError("The file does not have read permissions.")

    if not destination_dir.exists() or not destination_dir.is_dir():
        raise ValueError("The output directory does not exist or is not a folder.")

    if not os.access(destination_dir, os.W_OK):
        raise PermissionError(
            "The output directory does not have write permissions."
        )
    return True


def process_file(source: Path, destination_dir: Path, rails: int, operation: str) -> Path:
  
    rails = validate_key(rails) # Ensure the key is correct before starting

   # Complete Mediation and Least Privilege
    validate_file_security(source)
    validate_file_permissions(source, destination_dir)

    
    text = validate_file_encoding(source.read_bytes()) # Read the entire file contents as UTF-8

    # Execute the requested operation (Encrypt/Decrypt) and assign a suffix for the output filename
    if operation == "Encrypt":
        result = encrypt(text, rails)
        suffix = "encrypted"
    elif operation == "Decrypt":
        result = decrypt(text, rails)
        suffix = "decrypted"

    else:
        raise ValueError("Operation must be 'Encrypt' or 'Decrypt'.")

    # Set the output filename and use a while loop to add a number,preventing overwriting existing files
    stem = source.stem
    output = destination_dir / f"{stem}_{suffix}.txt"
    number = 1
    while output.exists():
        output = destination_dir / f"{stem}_{suffix}_{number}.txt"
        number += 1

    # Write the result to the file (encrypted or decrypted)
    with output.open("wb") as file:
        file.write(result.encode("utf-8"))

    return output