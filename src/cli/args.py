import argparse


def build_parser() -> argparse.ArgumentParser:
    """Constructs and returns the argument parser."""
    arg_parser = argparse.ArgumentParser(
        prog="scaffold",
        description="Scaffold creates a directory structure from Emmet-like expression called Blueprint.\n"
        "It can also generate blueprint from a existing directory structure",
        epilog="This tool is built by Anish Shinde.",
    )

    arg_parser.add_argument(
        "-b",
        "--blueprint",
        metavar='"blueprint expression"',
        help="The scaffold blueprint expression (quoted)",
    )
    arg_parser.add_argument(
        "-o",
        "--out",
        metavar='"DIR"',
        default="scaffold_out",
        help="Output base directory (default: scaffold_out)",
    )
    arg_parser.add_argument(
        "--force",
        action="store_true",
        help="Force overwrite conflicting files/folders (dangerous)",
    )
    arg_parser.add_argument(
        "-d",
        "--dry-run",
        action="store_true",
        help="Emulate the steps without generating scaffold. Prints the action log.",
    )
    arg_parser.add_argument(
        "-g",
        "--get-blueprint",
        nargs="?",
        const=".",
        metavar='"DIR"',
        dest="get_blueprint",
        help="Generate blueprint for the specified existing directory (default: current directory)",
    )
    arg_parser.add_argument(
        "-s",
        "--save-template",
        nargs="?",
        const=True,
        metavar='"blueprint expression"',
        dest="save_template",
        help="Save the blueprint as template",
    )
    arg_parser.add_argument(
        "-t", "--template", metavar='"NAME"', help="Use a saved template by name"
    )
    arg_parser.add_argument(
        "-lt", "--list-templates", action="store_true", help="List all saved templates"
    )
    arg_parser.add_argument(
        "-dt",
        "--delete-template",
        metavar='"NAME"',
        help="Delete a saved template by name",
    )

    return arg_parser
