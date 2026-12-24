"""Command line: say it the way a synthesiser should."""

import argparse
import sys

from .normalize import normalize


def cmd_say(args):
    text = args.text
    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read().strip()
    if not text:
        raise SystemExit("give --text or --file")
    result = normalize(text)
    if args.trace:
        print(result.describe())
    else:
        print(result.spoken)
    if args.strict and result.warnings:
        return 1
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="tts-text-normalizer",
        description="Rewrite written text into what a speech synthesiser should say.",
    )
    subs = parser.add_subparsers(dest="command", required=True)
    say = subs.add_parser("say", help="print the spoken form")
    say.add_argument("--text")
    say.add_argument("--file")
    say.add_argument("--trace", action="store_true", help="show every rewrite and what was left alone")
    say.add_argument("--strict", action="store_true", help="exit 1 when something could not be read unambiguously")
    say.set_defaults(func=cmd_say)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
