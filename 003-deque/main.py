print("Custom Deque using list")

class Deque:
    def __init__(self):
        self.items = []

    def add_back(self, item):
        # Append new element to the end of the list
        self.items.append(item)

    def add_front(self, item):
        # Insert new element at specific index
        self.items.insert(0, item)

    def remove_back(self):
        # Pop the last element from the list (n-1)
        return self.items.pop()

    def remove_front(self):
        # Pop the first element from the list
        return self.items.pop(0)

    def add_at(self, index, item):
        self.items.insert(index, item)

    def remove_at(self, index):
        return self.items.pop(index)

    # Get element at specific index without removing
    def get_at(self, index):
        return self.items[index]

    # Update element at specific index
    def set_at(self, index, item):
        self.items[index] = item

    # Get head without removing
    def get_head(self):
        return self.items[0]

    def get_front(self):
        return self.get_head()

    # Get tail without removing
    def get_tail(self):
        return self.items[-1]
    def get_rear(self):
        return self.get_tail()
    def get_back(self):
        return self.get_tail()

    def remove_value(self, value):
        return self.items.remove(value)

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

    def __str__(self):
        return str(self.items)

deque1 = Deque()
deque1.add_front(1) # 1
deque1.add_back(2) # 1 2
deque1.add_front(3) # 3 1 2
deque1.add_back(4) # 3 1 2 4
deque1.add_back(5.5) # 3 1 2 4 5.5
deque1.add_back("str") # 3 1 2 4 5.5 "str"
deque1.add_back("str2") # 3 1 2 4 5.5 "str" "str2"
deque1.add_front(True)
deque1.add_front(False) 
deque1.add_front(None) 
deque1.add_front(0) 
deque1.add_front(-1) 
deque1.add_front(-2)
deque1.add_front(-3)
deque1.add_front(-4) 
deque1.add_front(-5)
deque1.add_back("TAIL")
deque1.add_front("HEAD")
print(deque1)
deque1.remove_value("str2")
print(deque1)
print(deque1.get_at(0))
print(deque1.get_head())
print(deque1.get_rear())
print(deque1.get_back())
print(deque1.get_tail())