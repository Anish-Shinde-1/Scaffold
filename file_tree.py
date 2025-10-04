
def visualize(tree: dict, prefix: str = ""):
    """
    Pretty-print the directory tree in ASCII style.
    """
    entries = list(tree.items())
    total = len(entries)
    
    for idx, (name, child) in enumerate(entries):
        if idx == (total - 1):      
            connector = "└── "
        else: 
            connector = "├── "
            
        print(prefix + connector + name + ("/" if child is not None else ""))

        if child is not None:
            # Recurse deeper; update prefix with either │ or spaces
            if idx == total - 1:
                extension = "    "
            else: 
                extension = "│   "
            
            visualize(child, prefix + extension)
            
            
# print("\nthis is after the dict is passed to the function")
# print(tree)
# # print("\n")
# print("this is after the dict is converted into list")
# print(entries)
# print("\n")            

# print("For Index : ")
# print(idx)
# print("name : ")
# print(name)
# print("and child : ")
# print(child)
# print("and total : ")
# print(total)