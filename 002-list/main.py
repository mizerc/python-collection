print("Built-in List")

# Create new array with 100 elements, from 0 to 99
arr = list(range(100))

# Print the array
print(arr)
print()

# Print the length of the array
print(len(arr))
print()

# Print the first element of the array
print(arr[0])
print()

# Print the last element of the array
print(arr[-1])
print()

# Use for each to print each element of the array
for element in arr:
    print(element)
print()

# Create new arr from previous arr, but with each element squared
squared = [x**2 for x in arr]
print(squared)
print()

# Create new arr from previous arr, but with each element cubed
cubed = [x**3 for x in arr]
print(cubed)
print()

# Create new arr from previous arr, but with each element incremented by 1
incremented = [x+1 for x in arr]
print(incremented)
print()

# Create new arr from previous arr, but with each element decremented by 1
decremented = [x-1 for x in arr]
print(decremented)
print()

# Add arr to a set
print("--------------------------------")
set1 = set(arr)
print(set1)
print()

# Add arr to a tuple
print("--------------------------------")
tuple1 = tuple(arr)
print(tuple1)
print()

# Add arr to a dictionary
print("--------------------------------")
dictionary1 = {x: x**2 for x in arr}
print(dictionary1)
print()

# Add arr to a dictionary using a for loop
print("--------------------------------")
dictionary2 = {}
for x in arr:
    dictionary2[x] = x**4
print(dictionary2)
print()

# Create a array with 10 elements, from 0 to 9
indexes = list(range(10))
# For 0 to 100, use indexes to add a new element to the array arr2
arr2 = []
for _ in range(10):
    for index in indexes:
        arr2.append(arr[index])
print(arr2)
print()

set2 = set(arr2)
print(set2)
print()
