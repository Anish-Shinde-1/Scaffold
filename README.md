# Scaffold

A small command-line tool that creates and extracts directory and file structures from a concise, Emmet-like expression (blueprint). Scaffold is intended to make repetitive folder/file creation fast, consistent and scriptable. It also supports reverse-parsing an existing directory into a blueprint and saving/using named templates.

---

## Table of contents

* Introduction & motivation
* Ideation
* Features
* Blueprint syntax (grammar & examples)
* Quick start / installation
* CLI usage and examples
* How it works (high level)
* Template manager (save / list / load / delete)
* Safety, conflict handling and rollback behavior
* Market analysis and real-world use cases
* Target users
* Developer notes — file map & key functions
* Roadmap
* Contributing & license

---

## Introduction
Scaffold exists to remove the tedious, repetitive work of creating folder and file skeletons. 

Rather than typing dozens of `mkdir` and `touch` commands or manually creating the same layout over and over, you can express the structure you want in a single compact string and let the tool generate it.

---

## Ideation

- I was reorganizing my project files and wanted to create many folders quickly.
- Tried using `mkdir`, but it wasn’t intuitive across platforms.
- Wanted a cross-platform CLI that could generate full file structures in one go.
- Have been facinated by Emmet for a while, so I thought:  
    _“What if I use Emmet-like syntax to describe folder trees?”_

So the tool would:
1. **Take Expression from CLI**  
    Example:
    
    ```bash
    scaffold -b "(Parent1>(Child1+Child2)) + (Parent2>({Child3.txt}+{Child4.docx}))"
    ```
    
2. **Parse Expression → Tree Structure**  
    The parser interprets the blueprint into nested folders/files.
    
3. **Visualize Structure**  
    The structure is printed as an ASCII tree for user confirmation.
    
4. **Generate**  
    Once confirmed, Scaffold creates the folders and files automatically.

---

## Features

* Emmet-like blueprint syntax to describe folder / file trees.
* Reverse mode: convert an existing directory tree into the same blueprint syntax.
* ASCII tree visualization of the parsed structure.
* Dry-run mode: show planned actions without touching disk.
* Template manager: save/load/list/delete named blueprints (stored in `templates.json` next to the code).
* Cross-platform: avoids shell-specific behavior.

---

## Blueprint syntax

Basic principles:

* folders are plain names: `foldername`
* files are wrapped in curly braces: `{filename.ext}`
* `A > B` means B is a child of A (A contains B)
* `A + B` means A and B are siblings (same parent)
* `( ... )` groups expressions so operators apply as expected

Grammar (informal):

```
expr   = term (('+' | '>') term)*
term   = folder | file | '(' expr ')'
folder = NAME
file   = '{' FILENAME '}'
```

Examples:

* `A + B + C` → creates three sibling folders: `A/`, `B/`, `C/`
* `A > (B + C)` → `A/` containing `B/` and `C/`
* `(App + Docs) > (README.md + LICENSE)` → both `App/` and `Docs/` get `README.md` and `LICENSE`
* `Project > (src > (api + db) + {setup.py})` → complex nested layout with a top-level file

For example:

```
(P1>(C1+C2)>(G1+G2)) + (P2>({C5.txt}+{C6.txt}))
```

This produces:

```
P1/
├── C1/
│   ├── G1/
│   └── G2/
└── C2/
    ├── G1/
    └── G2/

P2/
├── C5.txt
└── C6.txt
```

---

## Quick start / installation

Requirements: Python 3.8+

### As a script (quick)

Clone the repo and run with Python:

```bash
git clone https://github.com/Anish-Shinde-1/Scaffold.git
cd scaffold
python scaffold.py -b "MyApp>(src+tests+docs)"
```

### Make it a proper CLI (recommended for local use)

To call the command `scaffold ...` system-wide:

1. Add `entry_points` in `setup.py` (example included in the repo).
2. Install locally in editable mode:

```bash
pip install -e .
```

After this, `scaffold` is available system-wide:

```bash
scaffold -b "App>(src+assets+tests)"
```
---

## CLI usage

Basic commands and flags (summary):

```
-b, --blueprint "EXPR"          Provide blueprint expression to generate
-g, --get-blueprint [DIR]       Generate blueprint from existing directory (defaults to '.')
-o, --out "DIR"                 Output base directory (default: scaffold_out)
-d, --dry-run                   Show planned actions; do not write to disk
--force                         Force overwrite conflicting files/folders (dangerous)
-s, --save-template [EXPR]      Save template (two modes: -s "<expr>" saves directly;
                                -s used with -b/-g saves the generated blueprint)
-t, --template NAME             Use a saved template by name
-lt, --list-templates           List saved templates
-dt, --delete-template NAME     Delete a saved template
```

Typical flow:

1. Parse and visualize:

   ```bash
   scaffold -b "(A>(B+C))" -d
   ```
2. Confirm and generate:

   ```bash
   scaffold -b "(A>(B+C))" -o ./out_dir
   ```
3. Reverse a directory:

   ```bash
   scaffold -g path/to/project
   ```
4. Save a template:

   ```bash
   scaffold -s "(MyTemplate>(src+tests))"   # saves the literal blueprint
   scaffold -b "(A>B)" -s                   # saves the generated blueprint after generation
   scaffold -t MyTemplate -o new_project    # use a saved template
   ```

---


## Template manager

* Templates are stored in `templates.json` in the project folder.
* Commands:

  * Save a template directly: `scaffold -s "(...)"` (prompts for a name).
  * Save generated blueprint: `scaffold -b "..." -s` (saves the blueprint produced by parsing).
  * Use template: `scaffold -t <name>`
  * List templates: `scaffold -lt`
  * Delete: `scaffold -dt <name>`

Implementation notes: the manager reads and writes a JSON object with a `templates` mapping. On corrupted JSON it can recreate the file (after a prompt).

---

## Existing tools 
There are three main families of similar tools:

* **Project template generators** (Cookiecutter, Yeoman, framework CLIs)
* **Editor/IDE extensions** (VS Code folder generator extensions)
* **Command-line tools that inspect or record trees** (tools that print, archive, or analyze directory trees).

Scaffold occupies a different point: a lightweight, CLI-first tool that uses **compact, inline, Emmet-like syntax** for ad-hoc or repeatable structure generation, plus reverse capability and a simple template store.

Practical use cases:

* Bootstrapping new software projects (quickly create `src`, `tests`, `docs`, `config`, etc.).
* Enforcing organization in teams by distributing a canonical blueprint.
* Preparing reproducible experiment folders for data science and research.
* Automating document folder creation for small businesses (clients, invoices, reports).
* Instructor workflows: give students a scaffold command to start assignments in a consistent structure.
* CI/CD or automation scripts: prepare workspace directories before jobs.

Scaffold is most useful where people repeatedly create similar folder hierarchies and want a fast, scriptable, and consistent approach.

---

## Developer notes — file map & key functions

Core files:

* `scaffold.py` — CLI entrypoint, argument parsing, orchestration.
* `tokenizer.py` — turns string blueprint into token stream.
* `parser.py` — recursive-descent parser that builds nested dicts.
* `file_tree.py` — ASCII visualization of nested dict.
* `generator.py` — `Generator` class that actually writes folders/files with safety checks.
* `directory_parser.py` — reverse: directory -> nested dict -> blueprint string.
* `template_manager.py` — simple JSON-backed template store.

Key functions / methods:

* `tokenizer.tokenize(expr)` → `list[tuple]` tokens.
* `Parser(tokens).parse_family()` → nested dict for tree.
* `file_tree.visualize(tree)` → ASCII tree printed to stdout.
* `Generator(base, dry_run, force, rollback).generate_scaffold(tree)` → create items on disk.
* `dir_to_dict(path)` and `dict_to_blueprint(dict)` for reverse parsing.
* `TemplateManager.add_template(name, blueprint)`, `get_template(name)`, `list_templates()`, `delete_template(name)`.

---

## Roadmap

Planned next steps and optional features:

* File content embedding (e.g., Base64) so blueprints can include file contents.
* Template versioning (track changes to templates).
* Compression / bundle format for sharing a scaffold and its contents.
* File organizer add-on (sort/convert files according to rules).
* Optional GUI helper (simple wrapper) for non-CLI users.
* Unit tests for tokenizer/parser/generator to improve robustness.

---

## License

This project is licensed under the GNU General Public License v3.0. See the LICENSE file for details.

