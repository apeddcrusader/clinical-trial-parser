"""clinical-trial-parser CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from trial_parser.core import parse_trial
from trial_parser.utils import load_trial_text, result_to_dict, write_json


def cmd_parse(args: argparse.Namespace) -> None:
    """Parse a trial description file."""
    text = load_trial_text(Path(args.input))
    result = result_to_dict(parse_trial(text))

    if args.output:
        write_json(result, Path(args.output))
        print(f"Result written to {args.output}")

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        trial = result["trial"]
        print(f"Disease: {trial['disease'] or 'Unknown'}")
        print(f"Intervention: {trial['intervention'] or 'Unknown'}")
        print(f"Phase: {trial['phase'] or 'Unknown'}")
        print(f"Sample Size: {trial['sample_size'] or 'Unknown'}")
        print(f"Duration: {trial['duration'] or 'Unknown'}")
        print(f"Study Design: {trial['study_design'] or 'Unknown'}")
        if trial["primary_endpoints"]:
            print("Primary Endpoints:")
            for ep in trial["primary_endpoints"]:
                print(f"  - {ep}")
        if trial["secondary_endpoints"]:
            print("Secondary Endpoints:")
            for ep in trial["secondary_endpoints"]:
                print(f"  - {ep}")
        print(f"\nConfidence: {result['confidence']:.0%}")
        if result["warnings"]:
            print("Warnings:")
            for w in result["warnings"]:
                print(f"  - {w}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="clinical-trial-parser",
        description="Parse clinical trial descriptions into structured schema",
    )
    parser.add_argument("--version", action="version", version="0.1.0")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    parse_cmd = subparsers.add_parser("parse", help="Parse a trial description")
    parse_cmd.add_argument("--input", required=True, help="Path to trial text file")
    parse_cmd.add_argument("--output", help="Path to write JSON output")
    parse_cmd.add_argument(
        "--format",
        choices=["json", "text"],
        default="text",
        help="Output format",
    )

    args = parser.parse_args(argv)

    if args.command == "parse":
        cmd_parse(args)
    else:
        parser.print_help()
        sys.exit(1 if args.command is None else 0)


if __name__ == "__main__":
    main()
