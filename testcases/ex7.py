num = 7

if num%2==0:
    print("even")
else:
    print("odd")

for i in range(1,11):
    print(i)

files = ["img.jpg", "doc.pdf", "pic.jpg"]

for file in files:
    if file.endswith(".jpg"):
        print(file,"file is jpg format")
    else:
        print(file,"file is not jpg")
