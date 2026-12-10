"""
Content-Aware File Compression Tool
Module: Computing in Software Development

Huffman encoding and decoding. Gives common bytes short bit codes and
rare bytes long ones, based on how often each byte appears.

Author: Samuel Ogundele
Final Year Project, 2026-27
"""

import heapq
from collections import Counter


def build_tree(frequencies: dict):
    """Build the Huffman tree from a {byte: count} table.

    A leaf is just the byte value (an int). An internal node is a
    (left, right) tuple.
    """
    heap = []
    order = 0  # tie-breaker so heapq never has to compare two nodes
    for symbol in sorted(frequencies):
        heapq.heappush(heap, (frequencies[symbol], order, symbol))
        order += 1

    while len(heap) > 1:
        freq1, _, left = heapq.heappop(heap)
        freq2, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (freq1 + freq2, order, (left, right)))
        order += 1

    return heap[0][2]


def build_codes(node, prefix: str = "", codes: dict = None) -> dict:
    """Walk the tree and give each byte its bit code, e.g. {65: "0"}."""
    if codes is None:
        codes = {}
    if isinstance(node, int):          # leaf
        codes[node] = prefix or "0"    # a one-symbol file still needs a bit
    else:                              # internal node
        build_codes(node[0], prefix + "0", codes)
        build_codes(node[1], prefix + "1", codes)
    return codes


def compress(data: bytes) -> bytes:
    """Encode data with a Huffman code built from its byte frequencies.

    Output layout:
      2 bytes  number of different symbols
      5 bytes  per symbol: the byte (1) and its count (4)
      rest     the encoded bits, packed into bytes
    """
    if not data:
        return b""

    frequencies = Counter(data)
    codes = build_codes(build_tree(frequencies))

    output = bytearray()
    output += len(frequencies).to_bytes(2, "big")
    for symbol in sorted(frequencies):
        output.append(symbol)
        output += frequencies[symbol].to_bytes(4, "big")

    bits = "".join(codes[byte] for byte in data)
    bits += "0" * (-len(bits) % 8)     # pad to a whole number of bytes
    for i in range(0, len(bits), 8):
        output.append(int(bits[i:i + 8], 2))

    return bytes(output)


def decompress(data: bytes) -> bytes:
    """Rebuild the original data from Huffman-encoded bytes."""
    if not data:
        return b""

    symbol_count = int.from_bytes(data[0:2], "big")
    frequencies = {}
    pos = 2
    for _ in range(symbol_count):
        symbol = data[pos]
        frequencies[symbol] = int.from_bytes(data[pos + 1:pos + 5], "big")
        pos += 5

    total = sum(frequencies.values())  # how many bytes to rebuild
    root = build_tree(frequencies)

    if isinstance(root, int):          
        return bytes([root]) * total

    output = bytearray()
    node = root
    for byte in data[pos:]:
        for bit in format(byte, "08b"):
            node = node[0] if bit == "0" else node[1]
            if isinstance(node, int):  # reached a leaf
                output.append(node)
                if len(output) == total:
                    return bytes(output)  # ignore the padding bits
                node = root

    raise ValueError("Huffman data ended early")


if __name__ == "__main__":
    sample = b"A" * 50 + b"B" * 20 + b"C" * 10 + b"D" * 5
    compressed = compress(sample)
    restored = decompress(compressed)

    print("Codes:     ", build_codes(build_tree(Counter(sample))))
    print("Original:  ", len(sample), "bytes")
    print("Compressed:", len(compressed), "bytes")
    print("Round trip OK:", restored == sample)