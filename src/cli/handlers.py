import sys
from pathlib import Path

from parser import parser as myparser
from parser import tokenizer
from parser import directory_parser as dir_parser
from engine import generator as gen
from engine import template_manager
from utils import file_tree


def save_blueprint_interactive(blueprint: str, tm: template_manager.TemplateManager):
    """Prompts the user for a name and saves the blueprint."""
    name = input("Enter a name for the given blueprint: ").strip()
    if not gen.Generator.is_name_safe(name):
        print(
            "Invalid template name. Use letters, numbers and the characters: _ . -",
            file=sys.stderr,
        )
        return

    tm.add_template(name, blueprint)
    print(f"Blueprint saved as '{name}' successfully!")


def handle_templates(args, tm: template_manager.TemplateManager) -> bool:
    """Handles template listing, deletion, and standalone saving. Returns True if a terminal action was taken."""
    if args.list_templates:
        tm.list_templates()
        return True

    if args.delete_template:
        tm.delete_template(args.delete_template)
        return True

    if args.save_template is not None and isinstance(args.save_template, str):
        if args.blueprint or args.get_blueprint or args.template:
            print(
                "Error: when using -s with a blueprint string you must NOT combine it with -b, -g, -t or other flags.",
                file=sys.stderr,
            )
            return True

        blueprint_to_save = args.save_template.strip()
        if not blueprint_to_save:
            print(
                "Error: empty blueprint provided to -s/--save-template.",
                file=sys.stderr,
            )
            return True

        save_blueprint_interactive(blueprint_to_save, tm)
        return True

    return False


def handle_generation(args, tm: template_manager.TemplateManager):
    """Handles parsing a blueprint and generating the directory structure."""
    if args.template:
        try:
            args.blueprint = tm.get_template(args.template)
            print(f"Loaded '{args.template}' template successfully")
        except KeyError as e:
            print(e, file=sys.stderr)
            return

    print("Scaffold Generation Mode")
    print(f"Blueprint provided: {args.blueprint}")

    try:
        tokens = tokenizer.tokenize(args.blueprint)
        token_parser = myparser.Parser(tokens)
        dir_structure = token_parser.parse_family()
    except Exception as e:
        print(f"Blueprint Error: {e}")
        return

    if token_parser.peek() is not None:
        raise Exception(f"Unexpected token after blueprint end: {token_parser.peek()}")

    print("\nPlanned scaffold structure:\n")
    file_tree.visualize(dir_structure)

    out_path = Path(args.out).resolve()
    print(f"\nOut path: {out_path}")

    if args.force:
        print(
            "WARNING: You have used the force flag. Existing files may be permanently deleted and cannot be retrieved."
        )

    user_input = input("\nProceed with scaffold generation? (y/n): ")
    if not user_input.strip().lower().startswith("y"):
        print("Aborted (no changes made).")
        return

    scf_gen = gen.Generator(
        out_path, dry_run=args.dry_run, force=args.force, rollback=True
    )
    try:
        scf_gen.generate_scaffold(dir_structure)
        if args.dry_run:
            print("Dry Run successful\n")
        else:
            print("Scaffold has been successfully generated under:", out_path)
    except Exception as e:
        print(f"Error generating scaffold: {e}", file=sys.stderr)
        for p in scf_gen.creation_log:
            print(f"  - {p}")

    if args.save_template is True:
        save_blueprint_interactive(args.blueprint, tm)


def handle_extraction(args, tm: template_manager.TemplateManager):
    """Handles reverse-engineering a directory into a blueprint."""
    print("Blueprint Generation Mode")
    print(f"Path provided: {args.get_blueprint}")

    path = Path(args.get_blueprint)
    if not path.exists() or not path.is_dir():
        print(
            f"Error: path {path} does not exist or is not a directory.", file=sys.stderr
        )
        return

    nodes = dir_parser.dir_to_nodes(path)

    print("\nFile Tree of the given path:")
    file_tree.visualize(nodes)

    blueprint = dir_parser.nodes_to_blueprint(nodes)

    print("\nBlueprint has been successfully generated: ")
    print(blueprint, "\n")

    if args.save_template:
        save_blueprint_interactive(blueprint, tm)
