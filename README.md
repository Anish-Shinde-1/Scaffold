# Scaffold

A command-line tool that creates and extracts directory and file structures from a concise, Emmet-like expression called Blueprint. Scaffold is intended to make repetitive folder/file creation fast, consistent and scriptable. It also supports reverse-parsing an existing directory into a blueprint and saving/using named templates.

Rather than typing `mkdir` and `touch` commands or manually creating the same layout over and over, you can express the structure you want in a single compact string and let the tool generate it.


---

## Features

* Emmet-like blueprint syntax to describe folder / file trees.
* Reverse mode: convert an existing directory tree into the same blueprint syntax.
* ASCII tree visualization of the parsed structure.
* Dry-run mode: show planned actions without touching disk.
* Template manager: save/load/list/delete named blueprints (stored in `templates.json` next to the code).
* Cross-platform: avoids shell-specific behavior.

---

## The Blueprint Syntax

The Blueprint DSL uses a few simple rules to define hierarchies:

| Syntax | Concept | Description | Example |
| --- | --- | --- | --- |
| `name` | **Folder** | Plain text creates a folder. | `src` |
| `{name}` | **File** | Text wrapped in braces creates a file. | `{index.html}` |
| `>` | **Child** | Places the right item inside the left item. | `src > {main.py}` |
| `+` | **Sibling** | Places both items in the same directory. | `src + tests` |
| `()` | **Group** | Groups elements to control hierarchy scope. | `(App + Docs) > {README.md}` |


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


## Installation

**Requirements:** Python 3.10+

Clone the repository and install it globally using `pip`.

```bash
git clone https://github.com/Anish-Shinde-1/Scaffold.git
cd Scaffold
pip install -e .

```

You can now use the `scaffold` command from any terminal window.

---

## Usage

### Core Commands

| Flag | Name | Action |
| --- | --- | --- |
| `-b` | `--blueprint` | Generate a structure from a blueprint string. |
| `-g` | `--get-blueprint` | Reverse-engineer a directory into a blueprint (default: current dir). |
| `-o` | `--out` | Set the output target directory (default: `scaffold_out`). |
| `-d` | `--dry-run` | Visualize the structure and print actions *without* writing to disk. |
| `--force` |  | Overwrite existing files/folders if conflicts occur. |

### The Template Manager

Templates are saved at `~/.templates.json`, allowing you to scaffold your directories anywhere.

| Flag | Name | Action |
| --- | --- | --- |
| `-s` | `--save-template` | Save a blueprint as a template. |
| `-t` | `--template` | Generate a structure using a saved template name. |
| `-lt` | `--list-templates` | View all saved templates. |
| `-dt` | `--delete-template` | Remove a saved template. |

### Typical Workflow

1. **Test a blueprint safely:**
```bash
scaffold -b "(App>(src+tests))" -d

```


2. **Generate it:**
```bash
scaffold -b "(App>(src+tests))" -o ./my_new_app

```


3. **Extract a blueprint from an old project:**
```bash
scaffold -g ./path/to/old_project

```


4. **Save a reusable template:**
```bash
scaffold -s "(Server>(routes+controllers+{app.js}))"
scaffold -t MyNodeServer -o ./backend

```



---

## Developer Architecture

Scaffold utilizes a custom Object-Oriented AST (Abstract Syntax Tree) for reliable parsing and generation.

* **`src/cli/`**: Handles `argparse` routing and command execution logic.
* **`src/parser/`**:
    * `tokenizer.py`: A Regex-based lexer that converts Blueprint strings into semantic tokens.
    * `parser.py`: A recursive-descent parser that builds an AST (`DirectoryNode`, `FileNode`).
    * `directory_parser.py`: Traverses physical file systems to output ASTs and Blueprint strings.


* **`src/engine/`**:
    * `generator.py`: Walks the AST to safely construct physical directories with rollback capabilities.
    * `template_manager.py`: Manages the global JSON template registry.


* **`src/utils/`**: ASCII tree visualization logic.

---

## Roadmap

* **File Content Embedding:** Allow blueprints to specify default boilerplate content (e.g., via Base64 encoding).
* **Template Versioning:** Track changes to templates over time.
* **Compression Format:** Bundle a scaffold and its contents into a shareable archive.

## License

This project is licensed under the GNU General Public License v3.0. See the `LICENSE` file for details.



