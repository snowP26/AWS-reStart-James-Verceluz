print("Python has three numeric types: int, float, and complex")

def print_value(n):
    print(n)
    print(type(n))
    print(str(n) + " is of the data type " + str(type(n)))

print_value(1)
print_value(3.14)
print_value(5j)
print_value(True)
print_value(False)
