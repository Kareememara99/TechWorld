"""Backward-compatible entry point for the latest Samsung/Xiaomi catalog repair.

Use repair_catalog_families.py for the complete, idempotent family split.
"""
import argparse
from repair_catalog_families import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    run(args.apply)
