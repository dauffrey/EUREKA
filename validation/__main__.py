"""Run or replay an offline synthetic queue experiment."""
import argparse
from pathlib import Path

from .report import display, interval_text
from .storage import replay, run


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("run", allow_abbrev=False)
    create.add_argument("spec", type=Path)
    create.add_argument("--out", type=Path, required=True)
    commands.add_parser("replay").add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "run":
            result = run(args.spec, args.out)
            message = "run complete"
        else:
            result = replay(args.directory)
            message = "replay matched"
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    if "rates" in result:
        print(f"{message}: supported interval {interval_text(result)}")
        for rate in result["rates"]:
            print(f"p={rate['error_rate']}: {rate['decision']}, expected improvement "
                  f"{rate['expected']['improvement']} min/job")
        return
    print(f"{message}: {result['decision']}, expected improvement "
          f"{display(result['expected']['improvement'])} minutes per job")


if __name__ == "__main__":
    main()
