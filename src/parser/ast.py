from typing import List


class Node:
    def __init__(self, name: str):
        self.name = name


class FileNode(Node):
    def __repr__(self):
        return f"File({self.name})"


class DirectoryNode(Node):
    def __init__(self, name: str):
        super().__init__(name)
        self.children: List["Node"] = []

    def add_child(self, child: "Node"):
        self.children.append(child)

    def __repr__(self):
        return f"Dir({self.name}, children={self.children})"
