from pathlib import Path
from typing import Dict, List, Optional
import file_tree


def dir_to_dict(base_path):
    dir_tree = {}
    # current_path = base_path
    for path in base_path.iterdir():
        if path.is_dir():
            dir_tree[path.name] = dir_to_dict(path)
        elif path.is_file():
            dir_tree [path.name] = None
            
    return dir_tree

def dict_to_blueprint(directory_dict):

    blueprint = []
    for key, value in directory_dict.items():
        if value == None:
            blueprint.append("{"+str(key)+"}")
            # print(f"added file : {key}")
        elif type(value) is dict: ## if we use value is dict it literally compares the value to the dict class which will always return false
            nested_dict = dict_to_blueprint(value)
            if nested_dict == "":
                blueprint.append(key)
                # print(f"added folder : {key}")
            else:
                blueprint.append(key + " > " + nested_dict)
    
    if len(blueprint) == 0:
        return ""  # if directory is empty and has no chlidren  
    
    if len(blueprint) > 1:
        return "(" + " + ".join(blueprint) + ")"
    elif len(blueprint) == 1:
        return blueprint[0] #if only one item then no need for the plus sign
    
# -------------------------------------------------------------------------------------------------
         
# base_path = Path("C:/Users/Anish/Desktop/Project")
# # path_list = read_directory(base_path)
# directory_dict = dir_to_dict(base_path)
# print("\nFile Tree of the given path:")
# file_tree.visualize(directory_dict)         

# blueprint = dict_to_blueprint(directory_dict)
# print(blueprint)

# def read_directory(base_path): #redundant fucntion, flattens the directory structure 
#     pathlist = [] 
#     if base_path.is_dir():
#         for child in base_path.rglob("*"):
#             if child.is_file():
#                 print(f'File found : {child}')
#                 pathlist.append(child)
#             elif child.is_dir():
#                 print(f'Folder found : {child}')
#                 pathlist.append(child)
#     else:
#         print("Invalid base path")   
        
#     return pathlist
        
#     # print("\n")
#     # print(path_list) 
