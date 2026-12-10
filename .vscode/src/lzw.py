"""
Content-Aware File Compression Tool
Module: Computing in Software Development

LZW dictionary-based compression. Builds a dictionary of byte sequences
while reading the data and replaces repeated sequences with their codes.

Author: Samuel Ogundele
Final Year Project, 2026-27
"""

MAX_CODES = 65536  # each code is stored in 2 bytes (16 bits)


def compress(data: bytes) -> bytes:
    """Encode data as a sequence of 16-bit dictionary codes."""
    dictionary = {bytes([i]): i for i in range(256)}
    output = bytearray()
    current = b""

    for byte in data:
        candidate = current + bytes([byte])
        if candidate in dictionary:
            current = candidate                    # keep extending the match
        else:
            output += dictionary[current].to_bytes(2, "big")
            if len(dictionary) < MAX_CODES:
                dictionary[candidate] = len(dictionary)
            current = bytes([byte])                # start a new match

    if current:
        output += dictionary[current].to_bytes(2, "big")

    return bytes(output)


def decompress(data: bytes) -> bytes:
    """Rebuild the original data from 16-bit dictionary codes."""
    if len(data) % 2 != 0:
        raise ValueError("LZW data must contain an even number of bytes")
    if not data:
        return b""

    dictionary = {i: bytes([i]) for i in range(256)}
    codes = [int.from_bytes(data[i:i + 2], "big") for i in range(0, len(data), 2)]

    previous = dictionary[codes[0]]
    output = bytearray(previous)

    for code in codes[1:]:
        if code in dictionary:
            entry = dictionary[code]
        elif code == len(dictionary):
            # The code was created in the very last compress step, so it
            # isn't in our dictionary yet. It must be previous + its first byte.
            entry = previous + previous[:1]
        else:
            raise ValueError(f"Invalid LZW code: {code}")

        output += entry
        if len(dictionary) < MAX_CODES:
            dictionary[len(dictionary)] = previous + entry[:1]
        previous = entry

    return bytes(output)


if __name__ == "__main__":
    sample = b"the cat sat on the mat " * 20
    compressed = compress(sample)
    restored = decompress(compressed)

    print("Original:  ", len(sample), "bytes")
    print("Compressed:", len(compressed), "bytes")
    print("Round trip OK:", restored == sample)