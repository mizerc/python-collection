print("Built-in Dictionary")

# ----------------- INITIALIZATION -----------------

# Using dict constructor
dictionary3 = dict(name = "John", age = 36, country = "Norway")
print(dictionary3)
print()

# Built using empty and setting key-value pairs
dictionary1 = {}
dictionary1[1] = "One"
dictionary1[2] = "Two"
dictionary1[7] = "Three"
dictionary1[4] = "Four"
dictionary1[5] = "Five"
print(dictionary1)
print()

# Built using curly pairs of keys and values
dictionary2 = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five"}
print(dictionary2)

# Using string as key
dictionary3 = {"name": "John", "age": 36, "country": "Norway"}
print(dictionary3)
print()

# ----------------- IN OPERATOR -----------------

# Go over the dictionary and print each key and value
for key, value in dictionary2.items():
    print(key, value)
print()

# Go over the dictionary and print each key and value using a for loop
for key in dictionary2:
    print(key, dictionary2[key])
print()

# Go over the dictionary and print each value
for value in dictionary2.values():
    print(value)
print()

# ----------------- LEN -----------------

print(len(dictionary2))

print(type(dictionary2)) 