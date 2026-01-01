print("Built-in Set")

# ----------------- INITIALIZATION -----------------

set1 = set()

set1.add(1)
set1.add(1)
set1.add(1)
set1.add(1)
set1.add(2)
set1.add(3)
set1.add(4)
set1.add(5)
print(set1)
print()

set2 = set(range(10))
print(set2)
print()

set3 = set(range(10, 20))
print(set3)
print()

# Order not guaranteed
# Duplicates not allowed
set4 = {True, False, None, "String1", "String2", "String3", "String3"}
print(set4)
print()

# Set using comprehension
set5 = {x**2 for x in range(10)}
print(set5)
print()


# ----------------- ITERATION using IN OPERATOR -----------------

for element in set1:
    print(element)
print()

# ----------------- UNION OPERATION -----------------

setJ1 = {"a", "b", "c"}
setJ2 = {1, 2, 3}
setJ3 = setJ1.union(setJ2)
# setJ3 = setJ1 | setJ2 # Alternative syntax
print(setJ3) 
print()

# ----------------- INTERSECTION OPERATION -----------------

setI1 = {"a", "b", "c"}
setI2 = {1, 2, 3}
setI3 = setI1.intersection(setI2)
print(setI3)
print()

# setI3 = setI1 & setI2
# print(setI3)
# print()

# ----------------- DIFFERENCE OPERATION -----------------

setD1 = {"a", "b", "c"}
setD2 = {1, 2, 3}
setD3 = setD1.difference(setD2)
print(setD3)
print()

# setD3 = setD1 - setD2
# print(setD3)
# print()


# ----------------- UPDATE OPERATOR -----------------
# The update() method inserts all items from one set into another.
# The update() changes the original set, and does not return a new set.

setU1 = {"a", "b", "c"}
setU2 = {1, 2, 3}
setU1.update(setU2)
print(setU1)

