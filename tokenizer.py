
def tokenize(string):

    tokens = []
    i = 0
    
    while i < len(string):
        ch = string[i]
        
        if ch.isspace():            # get rid of spaces in the expression
            i+=1
            continue
        
        if ch == "{":
            j = i + 1               # we increase it by 1 so that while slicing we start from the first character of the file name
            i = j                   # remember the initial position of the pointer
            
            while i < len(string) and string[i] != "}":
                i+=1
                
            if i >= len(string):
                raise ValueError("Unclosed '{' for file parsing")
            
            tokens.append(("FILE", string[j:i].strip())) # extract the file name and store it the token list after removing trailing whitespaces
            
            i+=1
            continue
        
        if ch.isalnum() or ch in ("_", "-", "."):
            
            j = i
            
            while i < len(string) and (string[i].isalnum() or string[i] in ("_", "-", ".")):
                i += 1
            
            tokens.append(("FOLDER", string[j:i])) # extract the folder name and store it the token list
            continue            
        
        if ch in (">", "+", "(", ")"):
            tokens.append((ch,ch)) # add the operators to the token list
            i+=1
            continue
        
        raise ValueError(f"Unexpected character : {ch!r}")
        
    # print(f"The tokenized list of the inputted expression is : \n{tokens}\n")
      
    return tokens

# tokenize("(P1>(C1+C2+C3+C4)>(G1+G2)) + (P2>({C5.txt}+{C6.txt}))")


                
        
        
