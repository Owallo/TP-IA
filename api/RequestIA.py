import requests
from tqdm import tqdm

def download_file(url, file_path):
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    with open(file_path, 'wb') as f:
        for chunk in tqdm(response.iter_content(chunk_size=1024),total=total_size, unit='MB'):
            if chunk:
                f.write(chunk)
    return file_path

#print(download_file(3,"Python.gitignore"))

import re

def validate_email(email: str) -> bool:
    """
    Validate an email address using a regular expression.

    Args:
        email (str): The email address to validate.

    Returns:
        bool: True if the email is valid, False otherwise.
    """

    # Define the regex pattern for email validation
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]{2,}$"

    # Handle the case where email is None or an empty string
    if not email:
        return False

    # Check if the email matches the pattern
    if re.match(pattern, email):
        return True
    else:
        return False

#print(validate_email("@example.com"))