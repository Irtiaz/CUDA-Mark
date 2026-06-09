#!/usr/bin/env python3
import argparse

def vpt(vla, bid=0, tid=0, index=0, diff=0x15):
    vpt = (vla >> 24) - diff

    vpt <<= 8
    vpt += 0x39 * bid

    vpt <<= 16
    vpt |= ((vla & 0xffff) << 5) - 0x1f1c00

    vpt += 4 * (32 * index + tid)
    return vpt


def parse_hex_or_int(val):
    """Allow decimal or hex input."""
    return int(val, 0)


def main():
    parser = argparse.ArgumentParser(description="Compute VPT from VLA.")
    parser.add_argument("vla", type=parse_hex_or_int, help="VLA value (e.g., 0x7fffd2007a00)")
    parser.add_argument("--bid", type=parse_hex_or_int, default=0, help="Block ID (default: 0)")
    parser.add_argument("--tid", type=parse_hex_or_int, default=0, help="Thread ID (default: 0)")
    parser.add_argument("--index", type=parse_hex_or_int, default=0, help="Index (default: 0)")
    parser.add_argument("--diff", type=parse_hex_or_int, default=0x15, help="Diff value (default: 0x15)")

    args = parser.parse_args()

    result = vpt(args.vla, args.bid, args.tid, args.index, args.diff)

    print(f"{result:#x}")


if __name__ == "__main__":
    main()

