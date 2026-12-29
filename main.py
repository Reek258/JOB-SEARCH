import argparse
import logging
import sys


def build_parser():
    parser = argparse.ArgumentParser(prog="job-agent")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("profile")
    sub.add_parser("fetch")
    sub.add_parser("score")
    sub.add_parser("send")
    return parser


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = build_parser().parse_args(argv)
    logging.info("Command: %s (not implemented yet)", args.command)


if __name__ == "__main__":
    main()