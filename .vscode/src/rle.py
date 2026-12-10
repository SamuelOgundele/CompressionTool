"""
Content-Aware File Compression Tool
Module: Computing in Software Development

Run-length encoding and decoding. Replaces runs of the same byte with a
(count, byte) pair. 

Author: Samuel Ogundele
Final Year Project, 2026-27
"""

MAX_RUN = 255  # a run length must fit in a single byte


def compress(data: bytes) -> bytes:
    """Encode data as a sequence of (count, byte) pairs."""
    output = bytearray()
    i = 0
    while i < len(data):
        current = data[i]
        run_length = 1
        while (
            i + run_length < len(data)
            and data[i + run_length] == current
            and run_length < MAX_RUN
        ):
            run_length += 1
        output.append(run_length)
        output.append(current)
        i += run_length
    return bytes(output)


def decompress(data: bytes) -> bytes:
    """Rebuild the original data from (count, byte) pairs."""
    if len(data) % 2 != 0:
        raise ValueError("RLE data must contain an even number of bytes")
    output = bytearray()
    for i in range(0, len(data), 2):
        count, value = data[i], data[i + 1]
        output.extend([value] * count)
    return bytes(output)

if __name__ == "__main__":
    sample = b"AAAABBBCCD"
    compressed = compress(sample)
    restored = decompress(compressed)

    print("Original:  ", sample, len(sample), "bytes")
    print("Compressed:", list(compressed), len(compressed), "bytes")
    print("Restored:  ", restored)
    print("Round trip OK:", restored == sample)