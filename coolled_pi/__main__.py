"""Offline by default. Require both a destination and an explicit send flag."""

import argparse
import asyncio
import os

from . import MOTIFS, animation, frames, local_image, packets, scroll, send


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    source = cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--list", action="store_true")
    source.add_argument("--text")
    source.add_argument("--motif", metavar="ID")
    source.add_argument("--image", metavar="FILE")
    cli.add_argument("--original", action="store_true", help="Use all catalogue frames")
    cli.add_argument("--font", choices=("nunito", "jungle"), default="nunito")
    cli.add_argument("--speed", type=int, default=38)
    cli.add_argument("--direction", choices=("left", "right"), default="left")
    cli.add_argument("--color", default="#00ff00")
    cli.add_argument("--send", action="store_true")
    cli.add_argument("--address", default=os.getenv("COOLLED_ADDRESS"))
    args = cli.parse_args(argv)
    if args.list:
        for key, item in MOTIFS.items():
            print(key, item["name"])
        return
    if args.send and not args.address:
        cli.error("Set COOLLED_ADDRESS or use --address")
    if args.original and not args.motif:
        cli.error("--original requires --motif")
    try:
        if args.text is not None:
            data = scroll(
                args.text,
                font=args.font,
                color=args.color,
                speed=args.speed,
                direction=args.direction,
            )
        elif args.motif is not None:
            if args.motif not in MOTIFS:
                cli.error("Unknown ID. See --list")
            data = animation(frames(args.motif, original=args.original))
        else:
            data = local_image(args.image)
        batch = packets(data)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    print(
        f"{len(data)} program bytes, {len(batch)} BLE writes, {sum(map(len, batch))} wire bytes"
    )
    if not args.send:
        print("Offline preview. No device accessed.")
        return
    try:
        asyncio.run(asyncio.wait_for(send(args.address, batch), timeout=150))
    except Exception as exc:
        cli.exit(
            1,
            f"Write failed or incomplete ({type(exc).__name__}). Check the sign before retrying.\n",
        )
    print("Writes completed. Check the display visually.")


if __name__ == "__main__":
    main()
