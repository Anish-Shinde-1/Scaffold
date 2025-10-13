import copy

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
            left = self.attach_family_tree(left,right)
            
        return left
    
    def parse_children(self):
        """
        Parse the folder or file, give highest priority to '(' for correct coupling 
        """
        token = self.peek()
        
        if token is None:
            raise Exception("Unexpected End of Input in Heirarchy")
        
        if token[0] == "FOLDER":
            return {self.pop("FOLDER")[1]: {}}
        elif token[0] == "FILE":
            return {self.pop("FILE")[1]:None}
        elif token[0] == "(":
            self.pop("(")
            family_subtree = self.parse_family()
            self.pop(")")
            return family_subtree
        else:
            raise Exception("Unexpected token encountered in heirarchy")
        
    def join_family_tree(self, left, right): # merges two sibling dictionaries under the same parent.
        if left is None and right is None:
            return None
        
        if left is None or right is None:
            raise Exception("Conflict: Same name used for both file and folder")
        
        result = copy.deepcopy(left) # clone the dictionaries so different branches do not point to the same dictionary object
        
        for key, family_subtree in right.items():
            if key in result:
                result[key] = self.join_family_tree(result[key], family_subtree)
            else:
                result[key] = copy.deepcopy(family_subtree) 
                
        return result
    
    def attach_family_tree(self, left, right): # finds leaves in the left structure and places the right structure under those leaves developing the heirarchy
        
        result = {}
        
        for lname, ltree in left.items():
            if ltree is None:
                raise Exception(f"Cannot attach children to a file {lname}")

            new_family_subtree = copy.deepcopy(ltree)
            
            if not new_family_subtree:
                for rname, rtree in right.items():
                    new_family_subtree[rname] = copy.deepcopy(rtree)
            else:
                for child_name, child_subtree in new_family_subtree.items():
                    attached = self.attach_family_tree({child_name: child_subtree}, right)
                    new_family_subtree[child_name] = attached[child_name]
                    
            result[lname] = new_family_subtree
        
        return result
        
        
        
        
        
    