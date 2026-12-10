import argparse

from display import display_results
from gui import launch_app
from simulator import run_simulation


def build_parser():
    parser = argparse.ArgumentParser(
        description=(
            "FrameFlow - simulate FIFO, LRU, and Optimal page replacement. "
            "Run without arguments to open the graphical interface."
        )
    )
    parser.add_argument(
        "references",
        nargs="*",
        type=int,
        help="Page references, separated by spaces."
    )
    parser.add_argument(
        "-f",
        "--frames",
        type=int,
        default=3,
        help="Number of page frames (default: 3)."
    )
    parser.add_argument(
        "-a",
        "--algorithm",
        default="FIFO",
        choices=["FIFO", "LRU", "OPTIMAL"],
        help="Replacement algorithm (default: FIFO)."
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the graphical interface explicitly."
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.gui or not args.references:
        launch_app()
        return

    result = run_simulation(
        args.references,
        args.frames,
        args.algorithm
    )
    display_results(result)


if __name__ == "__main__":
    main()
