from pathlib import Path
from typing import List

from parser.ast import Node, FileNode, DirectoryNode


def dir_to_nodes(base_path: Path) -> List[Node]:
    """
    Recursively scans a physical directory and returns a list of AST Nodes.
    """
    nodes = []

    for path in base_path.iterdir():
        if path.is_dir():
            dir_node = DirectoryNode(path.name)
            dir_node.children = dir_to_nodes(path)
            nodes.append(dir_node)

        elif path.is_file():
            nodes.append(FileNode(path.name))

    return nodes


def nodes_to_blueprint(nodes: List[Node]) -> str:
    """
    Recursively converts a list of AST Nodes into a Blueprint DSL string.
    """
    if not nodes:
        return ""

    blueprint = []

    for node in nodes:
        if isinstance(node, FileNode):
            blueprint.append(f"{{{node.name}}}")

        elif isinstance(node, DirectoryNode):
            if not node.children:
                blueprint.append(node.name)
            else:
                nested_blueprint = nodes_to_blueprint(node.children)
                blueprint.append(f"{node.name} > {nested_blueprint}")

    if len(blueprint) > 1:
        return "(" + " + ".join(blueprint) + ")"
    elif len(blueprint) == 1:
        return blueprint[0]

    return ""
