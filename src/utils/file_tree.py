from typing import List
from parser.ast import Node, DirectoryNode


def visualize(nodes: List[Node], prefix: str = ""):
    """
    Pretty-print the directory tree in ASCII style.
    """
    total = len(nodes)

    for idx, node in enumerate(nodes):
        is_last = idx == total - 1
        connector = "└── " if is_last else "├── "

        is_dir = isinstance(node, DirectoryNode)

        print(prefix + connector + node.name + ("/" if is_dir else ""))

        if is_dir:
            extension = "    " if is_last else "│   "
            visualize(node.children, prefix + extension)
