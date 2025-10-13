import argparse
from pathlib import Path

import parser as myparser
import tokenizer
import file_tree
import generator as gen
import directory_parser as dir_parser
import template_manager 

def main():
    #create a arguement parser object
    arg_parser = argparse.ArgumentParser(
            prog="scaffold",
            description="Scaffold creates a directory structure from Emmet-like expression called Blueprint.\n" +
                        "It can also generate blueprint from a existing directory structure",
            epilog="This tool is built by Anish Shinde.")

    arg_parser.add_argument("-b","--blueprint",
                            metavar='"blueprint expression"',
                            help="The scaffold blueprint expression (quoted)")
    
    arg_parser.add_argument( "-o", "--out", 
                            metavar='"DIR"', 
                            default="scaffold_out",
                            help="Output base directory (default: scaffold_out)")
    
    arg_parser.add_argument("--force", 
                            action="store_true",
                            help="Force overwrite conflicting files/folders (dangerous)")
    
    arg_parser.add_argument("-d","--dry-run", 
                            action="store_true",
                            help="Emulate the steps of scaffold generation without actually generating scaffold. Prints the action log for user reference.")
    
    arg_parser.add_argument("-g", "--get-blueprint",
                            nargs="?",
                            const=".",
                            metavar='"DIR"',
                            dest="get_blueprint",
                            help="Generate blueprint for the specified existing directory (default: current directory)")
    
    arg_parser.add_argument("-s","--save-template",
                            nargs="?",
                            const=True,
                            metavar='"blueprint expression"',
                            dest="save_template",
                            help="Save the blueprint as template (either: -s \"<expr>\" to save-only, or -s as flag to save generated/inputted blueprint)")

    arg_parser.add_argument("-t", "--template",
                            metavar='"NAME"',
                            help="Use a saved template by name")

    arg_parser.add_argument("-lt","--list-templates",
                            action="store_true",
                            help="List all saved templates")

    arg_parser.add_argument("-dt", "--delete-template",
                            metavar='"NAME"',
                            help="Delete a saved template by name")

    #create arguement object consisting of all arguments
    args = arg_parser.parse_args()
    
    tm = template_manager.TemplateManager()
    
    # save template only
    if (args.save_template is not None) and (type(args.save_template) is str):
        
        if args.blueprint or args.get_blueprint or args.template:
            print("Error: when using -s with a blueprint string you must NOT combine it with -b/--blueprint, -g/--get-blueprint, -t/--template or other flags.")
            return
        
        blueprint_to_save = args.save_template.strip()
        
        if not blueprint_to_save:
            print("Error: empty blueprint provided to -s/--save-template.")
            return
        
        name = str(input("Enter a name for the given blueprint: ")).strip()
        
        if not gen.Generator.is_name_safe(name):
            print("Invalid template name. Use letters, numbers and the characters: _ . -")
            return
        
        tm.add_template(name, blueprint_to_save)    
        print(f"Blueprint saved as '{name}' successfully!")
        return
    
    if args.list_templates:
        tm.list_templates()
        return
    
    if args.delete_template:
        tm.delete_template(args.delete_template)
        return
    
    if args.template:
        try:
            args.blueprint = tm.get_template(args.template)
            print(f"Loaded '{args.template}' template successfully")
        except KeyError as e:
            print(e)
            return
    
        
    if args.blueprint and args.get_blueprint:
        print("You cannot use both --blueprint and --get-blueprint together")
        return

    if args.blueprint:
        print("Scaffold Generation Mode")
        print(f"Blueprint provided: {args.blueprint}")
        
        tokens = tokenizer.tokenize(args.blueprint)
        token_parser = myparser.Parser(tokens)
        dir_structure = token_parser.parse_family()
        
        print("\nPlanned scaffold structure:\n")
        file_tree.visualize(dir_structure)
        
        print("\nOut path :")
        print(Path(args.out).resolve())
        
        if args.force:
            print("You have used the force flag, if it deletes and replaces existing files in the specified directory, you will not be able to retrive them back. ")
            
        user_input = input("\nProceed with scaffold generation? (y/n): ")
        answer_is_yes = user_input.strip().lower().startswith("y")
        
        if answer_is_yes:
            base = Path(args.out)
            scf_gen = gen.Generator(base, dry_run=args.dry_run, force=args.force, rollback=True)
            try:
                scf_gen.generate_scaffold(dir_structure)
                if not args.dry_run:
                    print("Scaffold has been successfully generated under:", base)
                else:
                    print("Dry Run successful\n")
            except Exception as e:
                print("Error generating scaffold:", e)
                for p in scf_gen.creation_log:
                    print("  -", p)
        else:
            print("Aborted (no changes made).")
 
        if args.save_template is True:
            
            name = str(input("Enter a name for the given blueprint: ")).strip()
            if not gen.Generator.is_name_safe(name):
                print("Invalid template name. Use letters, numbers and the characters: _ . -")
            else:
                tm.add_template(name, args.blueprint)
                print(f"Blueprint '{args.blueprint}' saved as '{name}' successfully!")
        
        
    elif args.get_blueprint:
        print("Blueprint Generation Mode")
        print(f"Path provided: {args.get_blueprint}")
        
        path = Path(args.get_blueprint)
        
        if not path.exists() or not path.is_dir():
            print(f"Error: path {path} does not exist or is not a directory.")
            return
         
        dir_dict = dir_parser.dir_to_dict(path)
        print("\nFile Tree of the given path:")
        file_tree.visualize(dir_dict) 
        
        blueprint = dir_parser.dict_to_blueprint(dir_dict)
        
        print("\nBlueprint has been successfully generated: ")
        print(blueprint)
        print("\n")
        
        if args.save_template:
            name = input("Enter a name for the generated blueprint: ").strip()
            if not gen.Generator.is_name_safe(name):
                print("Invalid template name. Use letters, numbers and the characters: _ . -")
            else: 
                tm.add_template(name, blueprint)
                print(f"Blueprint saved as '{name}' successfully!")

        
    else:
        print("Error: You must provide either --blueprint or --get-blueprint")
        
if __name__ == "__main__":
    main()