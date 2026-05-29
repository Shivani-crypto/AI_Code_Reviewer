fruits = ["apple", "banana", "mango"]

for f in fruits:
    print(f)
    
fruits.append("grapes")
print(fruits)

employee = {
    "id": 101,
    "name": "Ravi",
    "salary": 25000
}
print(employee["name"])
for x,y in employee.items():
    print(x,":",y)


files = ["a.txt", "b.jpg", "c.pdf", "d.txt"]
txt_files=[]

for file in files:
    if file.endswith(".txt"):
        txt_files.append(file)

print("list of text files:",txt_files)
        

    
    
