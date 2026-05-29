def check_even_or_odd(num):
    if num%2==0:
        return "even"
    else:
        return "odd"
print(check_even_or_odd(4))    
print(check_even_or_odd(243))

def find_text_files(files):
    txt_files=[]
    for file in files:
        if file.endswith(".txt"):
            txt_files.append(file)
    return (txt_files)

print(find_text_files(["a.txt","b.txt","c.txt","d.jpg","e.png"]))   
            
    
