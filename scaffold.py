import argparse
from pathlib import Path

import parser as myparser
import tokenizer
import file_tree
import generator as gen


def main():
    #create a arguement parser object
    arg_parser = argparse.ArgumentParser(
            prog="scaffold",
            description="Scaffold directory structure from Emmet-like expression",
            epilog="This tool was built by Anish Shinde."
        )

    arg_parser.add_argument("expr", help="The scaffold expression (quoted)")
    
    arg_parser.add_argument( "-o", "--out", metavar="\"DIR\"", default="scaffold_out",
                            help="Output base directory (default: scaffold_out)")
    
    arg_parser.add_argument("-y", "--yes", action="store_true",
                            help="Skip confirmation and generate immediately")
    
    arg_parser.add_argument("--force", action="store_true",
                            help="Force overwrite conflicting files/folders (dangerous)")

    #create arguement object consisting of all arguments
    args = arg_parser.parse_args()
    expression = args.expr
    print(f"Arguemt Passed : {expression}")

    # TEST CASES
    # (P1>(C1+C2+C3+C4)>(G1+G2)) + (P2>({C5.txt}+{C6.txt}))
    # A+B+C
    # Project > (src + tests) > {main.py} + {test_main.py} 
    # (App + Docs) > (README.md + LICENSE)
    # Root > (lib > (core + utils) + {setup.py}) + (examples > demo)
    # (Client + Server) > (src > (api + db) + {config.json}) + (docs > {README.md})#


    # Tokenize & parse
    tokens = tokenizer.tokenize(expression)
    token_parser = myparser.Parser(tokens)
    dir_structure = token_parser.parse_family()
    print(f"The parsed directory structure is : \n{dir_structure}\n")

    # Visualize tree (ASCII)
    print("\nPlanned scaffold structure:\n")
    file_tree.visualize(dir_structure)
    
    print("Out path :")
    print(Path(args.out))

    ans = args.yes
       
    if not ans:
        answer = input("\nProceed with scaffold generation? (y/n): ")
        ans = answer.strip().lower().startswith("y")

    if ans:
        base = Path(args.out)
        scf_gen = gen.Generator(base, dry_run=False, force=args.force, rollback=False)
        try:
            log = scf_gen.generate_scaffold(dir_structure)
            print("Scaffold has been successfully generated under:", base)
        except Exception as e:
            print(scf_gen.creation_log)
            print("Error generating scaffold:", e)
    else:
        print("Aborted (no changes made).")

if __name__ == "__main__":
    main()

