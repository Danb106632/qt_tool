"""A simple test script that prints a few lines.

This file is intentionally standalone — it has no imports from the tool
itself, so it can be edited or replaced freely while the app is running.
Just hit *Refresh* after adding or editing a script in this folder.

Try passing arguments, e.g. in the Args field:  --name World --count 3
"""

import sys
import time
import argparse


def main():
    parser = argparse.ArgumentParser(description="Test print script")
    parser.add_argument("--name", default="test_print_script", help="Name to greet")
    parser.add_argument("--count", type=int, default=5, help="Number of lines to count")
    args = parser.parse_args()

    print(f"Hello from {args.name}!")
    print(f"  sys.argv = {sys.argv}")
    for i in range(1, args.count + 1):
        print(f"  counting... {i}")
        time.sleep(0.3)
    print("Done!")


if __name__ == "__main__":
    main()