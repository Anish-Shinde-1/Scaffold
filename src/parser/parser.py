import copy

from parser.ast import Node, DirectoryNode, FileNode


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        """
        Get the token in the current position
        """
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]

        return None

    def pop(self, expected=None):
        """
        Pop the token form the list and return it
        """
        token = self.peek()

        if token is None:
            raise Exception("Unexpected End Of Input")

        if expected and token[0] != expected and token[1] != expected:
            raise Exception(f"Expected value = {expected}, but encountered {token}")

        self.pos += 1
        return token

    def parse_family(self):
        """
        Parse low priority '+' for nodes at the same level
        """
        left = self.parse_heirarchy()

        while self.peek() and self.peek()[0] == "+":
            self.pop("+")
            right = self.parse_heirarchy()
            left = self.join_family_tree(left, right)

        return left

    def parse_heirarchy(self):
        """
        Parse high priority '>' for assesing child to parent relationship of nodes
        """
        left = self.parse_children()

        while self.peek() and self.peek()[0] == ">":
            self.pop(">")
            right = self.parse_children()

            left = self.attach_family_tree(left, right)

        return left

    def parse_children(self):
        """
        Parse the folder or file, give highest priority to '(' for correct coupling
        """
        token = self.peek()

        if token is None:
            raise Exception("Unexpected End of Input")

        if token[0] == "FOLDER":
            return [DirectoryNode(self.pop("FOLDER")[1])]

        elif token[0] == "FILE":
            return [FileNode(self.pop("FILE")[1])]

        elif token[0] == "(":
            self.pop("(")
            family = self.parse_family()
            self.pop(")")
            return family

        raise Exception("Unexpected token")

    def join_family_tree(self, left: list[Node], right: list[Node]) -> list[Node]:
        """
        Merges two sibling lists of nodes under the same parent.
        """
        if not left:
            return copy.deepcopy(right)
        if not right:
            return copy.deepcopy(left)

        result_dict = {node.name: copy.deepcopy(node) for node in left}

        for r_node in right:
            if r_node.name in result_dict:
                l_node = result_dict[r_node.name]

                if isinstance(l_node, FileNode) and isinstance(r_node, FileNode):
                    pass
                elif isinstance(l_node, FileNode) or isinstance(r_node, FileNode):
                    raise Exception(
                        f"Conflict: Same name '{r_node.name}' used for both file and folder"
                    )
                else:
                    assert isinstance(l_node, DirectoryNode)
                    assert isinstance(r_node, DirectoryNode)

                    l_node.children = self.join_family_tree(
                        l_node.children, r_node.children
                    )
            else:
                result_dict[r_node.name] = copy.deepcopy(r_node)

        return list(result_dict.values())

    def attach_family_tree(self, parents, children):
        """
        Finds leaves in the left structure and places the right structure under those leaves developing the heirarchy
        """
        result = []
        for node in parents:
            node_copy = copy.deepcopy(node)

            if isinstance(node_copy, FileNode):
                raise Exception(f"Cannot attach children to file '{node_copy.name}'")

            if not node_copy.children:
                node_copy.children = copy.deepcopy(children)

            else:
                node_copy.children = self.attach_family_tree(
                    node_copy.children,
                    children,
                )

            result.append(node_copy)

        return result
