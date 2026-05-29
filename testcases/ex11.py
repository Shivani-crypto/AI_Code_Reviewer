def square_num(num):
    return num*num

print(square_num(12))

def check_pos_or_neg(num):
    if num>0:
        return f"{num} is positive"
    else:
        return f"{num} is negative"

print(check_pos_or_neg(12))

def count_jpg(files):
    jpg_count=0
    for file in files:
        if file.endswith(".jpg"):
            jpg_count+=1

    return f"jpg files count is {jpg_count}"
print(count_jpg(["a.txt","b.jpg","c.png","d.jpg","e.jpg"]))
