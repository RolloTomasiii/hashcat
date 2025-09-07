#!/usr/bin/env python3
"""
Compute the number of strings and required storage for saving to a UTF-8 txt file
under the following rules:

- Character set includes:
  - ASCII digits (0-9)
  - ASCII lowercase letters (a-z)
  - ASCII uppercase letters (A-Z)
  - ASCII punctuation (Python's string.punctuation)
  - Hebrew letters U+05D0..U+05EA (א..ת), inclusive (includes final forms)
- String lengths: 2..10
- Exclude all-digit strings (pure numeric) from counting and storage
- One string per line, with a single '\n' newline on Linux

Assumptions:
- ASCII characters are 1 byte each in UTF-8.
- Hebrew letters (א..ת) are encoded as 2 bytes each in UTF-8.

This program prints totals and a per-length breakdown.
"""

from __future__ import annotations

import math
import string
from typing import Dict, List, Tuple


def human_readable_bytes(n: int) -> str:
    """Return a concise human-readable byte size using powers of 1024."""
    if n < 1024:
        return f"{n} B"
    units = ["KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB"]
    value = float(n)
    for unit in units:
        value /= 1024.0
        if abs(value) < 1024.0:
            return f"{value:.3f} {unit}"
    return f"{value:.3f} YB"


def compute_counts_and_storage(
    min_length: int = 2,
    max_length: int = 10,
) -> Tuple[int, int, List[Dict[str, int]]]:
    """
    Compute:
    - total_count: number of valid strings
    - total_storage_bytes: total bytes if saved to txt (UTF-8, one per line, '\n')
    - per_length: list with per-length breakdown dicts
    """

    # Character set sizes
    count_digits = 10
    count_lower = 26
    count_upper = 26
    count_punct = len(string.punctuation)  # 32

    # Hebrew letters א..ת inclusive. This range includes final forms; count is 27.
    hebrew_letters = [chr(c) for c in range(ord("א"), ord("ת") + 1)]
    count_hebrew = len(hebrew_letters)  # 27

    count_ascii = count_digits + count_lower + count_upper + count_punct  # 94
    alphabet_size = count_ascii + count_hebrew  # 121 if count_hebrew=27? Wait: 94+27=121

    # Sanity asserts
    assert count_punct == 32, "Expected 32 ASCII punctuation characters"
    assert count_ascii == 94, "Expected 94 ASCII characters (digits+letters+punct)"

    per_length: List[Dict[str, int]] = []
    total_count = 0
    total_storage_bytes = 0

    for length in range(min_length, max_length + 1):
        total_all = pow(alphabet_size, length)
        total_all_digit = pow(count_digits, length)

        # Exclude pure numeric strings
        valid_count = total_all - total_all_digit

        # Bytes per line:
        # For a given string s: bytes = sum(1 for ASCII chars) + sum(2 for Hebrew chars)
        #                      = length + (number of Hebrew chars in s)
        # Summed across all valid strings of this length:
        # - Sum of lengths = length * valid_count
        # - Sum of Hebrew counts across all strings = length * count_hebrew * alphabet_size^(length-1)
        #   (excluding all-digit strings does not change this sum, because all-digit strings
        #    contain zero Hebrew characters)
        sum_bytes_without_newlines = (
            length * valid_count
            + length * count_hebrew * pow(alphabet_size, length - 1)
        )

        # Add one '\n' per line (1 byte in UTF-8 on Linux)
        sum_newlines = valid_count

        storage_bytes = sum_bytes_without_newlines + sum_newlines

        per_length.append(
            {
                "length": length,
                "valid_count": valid_count,
                "storage_bytes": storage_bytes,
            }
        )

        total_count += valid_count
        total_storage_bytes += storage_bytes

    return total_count, total_storage_bytes, per_length


def main() -> None:
    total_count, total_storage_bytes, per_length = compute_counts_and_storage(
        min_length=2, max_length=10
    )

    # Character set disclosure (for clarity)
    count_digits = 10
    count_lower = 26
    count_upper = 26
    count_punct = len(string.punctuation)
    count_hebrew = len([chr(c) for c in range(ord("א"), ord("ת") + 1)])
    count_ascii = count_digits + count_lower + count_upper + count_punct
    alphabet_size = count_ascii + count_hebrew

    print("Character set sizes:")
    print(f"- Digits: {count_digits}")
    print(f"- Lowercase: {count_lower}")
    print(f"- Uppercase: {count_upper}")
    print(f"- ASCII punctuation: {count_punct}")
    print(f"- Hebrew letters (א..ת inclusive): {count_hebrew}")
    print(f"- ASCII total: {count_ascii}")
    print(f"- Alphabet total: {alphabet_size}")
    print()

    print("Per length breakdown (length 2..10):")
    for row in per_length:
        length = row["length"]
        valid_count = row["valid_count"]
        storage_bytes = row["storage_bytes"]
        print(
            f"L={length}: count={valid_count} | storage={storage_bytes} bytes ({human_readable_bytes(storage_bytes)})"
        )
    print()

    print("Totals:")
    print(f"- Total valid strings: {total_count}")
    print(
        f"- Total storage (UTF-8, one per line): {total_storage_bytes} bytes ({human_readable_bytes(total_storage_bytes)})"
    )


if __name__ == "__main__":
    main()

