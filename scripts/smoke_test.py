"""Send two images to a running backend and save the result.

Usage:
    python scripts/smoke_test.py person.jpg garment.jpg --prompt shirt
"""
import argparse
from pathlib import Path

import requests


def main():
    parser = argparse.ArgumentParser(description="Smoke-test the /generate endpoint")
    parser.add_argument("person", type=Path, help="Photo of the person (image1)")
    parser.add_argument("garment", type=Path, help="Garment image to paste in (image2)")
    parser.add_argument("--prompt", default="shirt", help="What to segment in the person photo")
    parser.add_argument("--threshold", type=float, default=0.3, help="GroundingDINO box threshold")
    parser.add_argument("--url", default="http://127.0.0.1:8000/generate")
    parser.add_argument("--out", type=Path, default=Path("result.png"))
    args = parser.parse_args()

    with args.person.open("rb") as person, args.garment.open("rb") as garment:
        res = requests.post(
            args.url,
            files={"image1": (args.person.name, person), "image2": (args.garment.name, garment)},
            data={"prompt": args.prompt, "threshold": args.threshold},
            timeout=300,  # first run loads SAM and GroundingDINO
        )

    if res.ok:
        args.out.write_bytes(res.content)
        print(f"Saved {args.out}")
    else:
        print(f"Error {res.status_code}: {res.text}")


if __name__ == "__main__":
    main()
