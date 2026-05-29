from pathlib import Path
from typing import List
import shutil

from parser.ast import Node, DirectoryNode, FileNode


class Generator:
    def __init__(
        self,
        base: Path,
        dry_run: bool = True,
        force: bool = False,
        rollback: bool = True,
    ):

        self.absolute_base_path = base
        self.dry_run: bool = dry_run
        self.force: bool = force
        self.rollback: bool = rollback
        self.creation_log: List[Path] = []
        self.action_log: List[str] = []

    @staticmethod
    def is_name_safe(name: str) -> bool:
        if not name or name in (".", ".."):
            return False
        
        if not name.strip():
            return False

        if "/" in name or "\\" in name:
            return False

        uppercase_name = name.upper().split(".")[0]

        if uppercase_name in {"CON", "PRN", "AUX", "NUL"} or any(
            uppercase_name.startswith(f"COM{i}") or uppercase_name.startswith(f"LPT{i}")
            for i in range(1, 10)
        ):
            return False

        return True

    def ensure_path_within_base(self, target: Path):
        base_path = self.absolute_base_path.resolve()

        try:
            target_path = target.resolve()
        except FileNotFoundError:
            target_path = target.parent.resolve() / target.name

        try:
            if target_path.is_relative_to(base_path):
                return
            else:
                raise ValueError(
                    f"Target path: {target_path} exceeds the scope of base path: {base_path}"
                )
        except AttributeError:
            base_string = str(base_path).replace("\\", "/").rstrip("/")
            target_string = str(target_path).replace("\\", "/").rstrip("/")

            if (target_string == base_string) or target_string.startswith(
                base_string + "/"
            ):
                return

        raise ValueError(
            f"Target path: {target_path} exceeds the scope of base path: {base_path}"
        )

    def create_file(self, file_path: Path):
        if file_path.exists():
            return
        else:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.touch()
            self.creation_log.append(file_path)

    def create_folder(self, folder_path: Path):
        if folder_path.exists():
            return
        else:
            folder_path.mkdir(parents=True, exist_ok=True)
            self.creation_log.append(folder_path)

    def walk_tree(self, current_path: Path, node: Node):
        if not self.is_name_safe(node.name):
            raise ValueError(f"Unsafe name: {node.name!r}")

        target = current_path / node.name
        self.ensure_path_within_base(target)

        if isinstance(node, FileNode):
            if target.exists():
                if target.is_dir():
                    if not self.force:
                        raise FileExistsError(
                            f"Conflict: expected file but found folder: {target}"
                        )
                    else:
                        shutil.rmtree(target)
                else:
                    if self.dry_run:
                        self.action_log.append(f"Skip existing file {target}")
                    return

            if self.dry_run:
                self.action_log.append(f"Create file {target}")
            else:
                self.create_file(target)

        elif isinstance(node, DirectoryNode):
            if target.exists():
                if target.is_file():
                    if not self.force:
                        raise FileExistsError(
                            f"Conflict: expected folder but found file: {target}"
                        )
                    else:
                        target.unlink()

            if self.dry_run:
                self.action_log.append(f"Create directory {target}")
            else:
                self.create_folder(target)

            for child in node.children:
                self.walk_tree(target, child)

    def generate_scaffold(self, tree: List[Node]) -> List[Path]:
        base = self.absolute_base_path.resolve()

        if not base.exists():
            if self.dry_run:
                self.action_log.append(f"Create Base Directory {base}")
            else:
                base.mkdir(parents=True, exist_ok=True)
                self.creation_log.append(base)

        try:
            for node in tree:
                self.walk_tree(base, node)
        except Exception:
            if self.rollback and not self.dry_run and self.creation_log:
                for p in reversed(self.creation_log):
                    try:
                        if p.exists() and p.is_file():
                            p.unlink()
                        elif p.exists() and p.is_dir():
                            try:
                                p.rmdir()
                            except OSError:
                                pass
                    except Exception:
                        pass
            raise

        if self.dry_run:
            for a in self.action_log:
                print(a)
            print("\nNo new files or folders were created during the dry run.")
            return []
        else:
            print("Created:")
            for p in self.creation_log:
                print(" -", p)

        if not self.creation_log:
            print("\nNo new files or folders were created, or all already existed.")

        return self.creation_log
