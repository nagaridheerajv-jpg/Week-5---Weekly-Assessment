
import hashlib


def file_hash(path):

    sha256 = hashlib.sha256()

    with open(path, "rb") as file:

        for block in iter(
            lambda: file.read(4096),
            b""
        ):

            sha256.update(block)

    return sha256.hexdigest()