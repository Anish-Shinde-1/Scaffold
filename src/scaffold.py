import sys

from cli.args import build_parser
from cli.handlers import handle_templates, handle_generation, handle_extraction
from engine.template_manager import TemplateManager


def main():
    parser = build_parser()
    args = parser.parse_args()
    tm = TemplateManager()

    if handle_templates(args, tm):
        return

    if args.blueprint and args.get_blueprint:
        print(
            "Error: You cannot use both --blueprint and --get-blueprint together",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.blueprint or args.template:
        handle_generation(args, tm)
    elif args.get_blueprint:
        handle_extraction(args, tm)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
