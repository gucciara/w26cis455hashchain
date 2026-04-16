#!/usr/bin/env python3

from __future__ import annotations

import argparse
import hashlib
import os
import sys
from typing import List

CHUNK_SIZE = 1024 * 1024  # 1 MB


def get_hasher(algo: str):
    algo = algo.lower()
    if algo == "sha1":
        return hashlib.sha1()
    if algo == "md5":
        return hashlib.md5()
    raise ValueError(f"Unsupported algorithm: {algo}")


def hash_bytes(data: bytes, algo: str) -> str:
    h = get_hasher(algo)
    h.update(data)
    return h.hexdigest()


def hash_file(path: str, algo: str) -> str:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Not a file or does not exist: {path}")

    h = get_hasher(algo)
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def build_next_level(level_hashes: List[str], algo: str) -> List[str]:
    if not level_hashes:
        return []

    next_level = []

    for i in range(0, len(level_hashes), 2):
        left = level_hashes[i]

        if i + 1 < len(level_hashes):
            right = level_hashes[i + 1]
        else:
            # Duplicate last hash when odd number of nodes
            right = left

        combined = (left + right).encode("utf-8")
        parent = hash_bytes(combined, algo)
        next_level.append(parent)

    return next_level


def compute_merkle_root(file_paths: List[str], algo: str, show_levels: bool = False) -> str:
    if not file_paths:
        raise ValueError("At least one file path must be provided.")

    # Hash each file as a leaf
    leaf_hashes = [hash_file(path, algo) for path in file_paths]

    if show_levels:
        print("\nLeaf hashes:")
        for path, h in zip(file_paths, leaf_hashes):
            print(f"  {path}: {h}")

    current_level = leaf_hashes
    level_num = 0

    while len(current_level) > 1:
        current_level = build_next_level(current_level, algo)
        level_num += 1

        if show_levels:
            print(f"\nLevel {level_num}:")
            for idx, h in enumerate(current_level):
                print(f"  Node {idx}: {h}")

    return current_level[0]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compute a Merkle tree top hash for a list of files."
    )
    parser.add_argument(
        "files",
        nargs="+",
        help="Paths to files used as leaf nodes in the Merkle tree."
    )
    parser.add_argument(
        "--algo",
        choices=["sha1", "md5"],
        default="sha1",
        help="Hashing algorithm to use (default: sha1)."
    )
    parser.add_argument(
        "--show-levels",
        action="store_true",
        help="Print leaf hashes and intermediate tree levels."
    )
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        top_hash = compute_merkle_root(args.files, args.algo, args.show_levels)
        print("\nTop Hash:", top_hash)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()