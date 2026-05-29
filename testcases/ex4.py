lst = [1,2,3,4,2,1]

duplicates = []

for x in lst:
    print(f"each count x={x}",lst.count(x))
    if lst.count(x)>1 and x not in duplicates:
        duplicates.append(x)
 
print(duplicates)
        
        
