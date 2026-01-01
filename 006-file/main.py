print("File Writing")

# ----------------- WRITE TO FILE -----------------

file1 = open("file1.txt", "w")
file1.write("Hello, world!")
file1.write("Hello, world 2!\n")
file1.write("Hello, world 3!\n")
file1.close()

# ----------------- APPEND TO FILE -----------------

file1 = open("file1.txt", "a")
file1.write("Hello, world 4!\n")
file1.write("Hello, world 5!\n")
file1.write("Hello, world 6!\n")
file1.close()

# ----------------- READ FROM FILE -----------------

file1 = open("file1.txt", "r")
content = file1.read()
print(content)
file1.close()

# ----------------- READ FROM JSON FILE -----------------

file1 = open("state_capitals.json", "r")
content = file1.read()
file1.close()
import json
json_content = json.loads(content) # json_content type is dict
for key, value in json_content.items():
    # print(key, value["name"], value["capital"])
    print(f"Key: {key} => Name: {value['name']} - Capital: {value['capital']}")

# ----------------- COMPUTE FISTANCE FROM CITY TO CITY -----------------

print("--------------------------------")
target_city = "New York"
target_city_key = None
target_city_value = None
#  Find the target city
for key, value in json_content.items():
    if value["name"] == target_city:
        print(f"Key: {key} => Name: {value['name']} - Capital: {value['capital']}")
        target_city_key = key
        target_city_value = value
        break

# Harvesine method
import math
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c  # distance in kilometers

# For each city, compute the distance to the target city
distances = []
for key, value in json_content.items():
    if value["name"] != target_city:
        target_lon = float(target_city_value["long"])
        target_lat = float(target_city_value["lat"])
        lon = float(value["long"])
        lat = float(value["lat"])
        distance = haversine(target_lat, target_lon, lat, lon)
        print(f"Distance from {value['name']} to {target_city}: {distance}")
        distances.append({
            "city": value["name"],
            "distance": distance
        })

# Sort the distances by distance
# distances.sort(key=lambda x: x["distance"])
sorted_distances = sorted(distances, key=lambda x: x["distance"])

# Print the distances
for idx, distance in enumerate(sorted_distances):
    print(f"{idx} City: {distance['city']} - Distance: {distance['distance']}")

# Print the closest city
print(f"Closest capital city to {target_city}: {sorted_distances[0]['city']} - Distance: {sorted_distances[0]['distance']} km")

# ----------------- GRAPH and DIJKSTRA'S ALGORITHM -----------------

class Graph:
    def __init__(self):
        self.graph = {}

    def add_vertex(self, vertex):
        self.graph[vertex] = []

    def add_edge(self, vertex1, vertex2, weight):
        self.graph[vertex1].append((vertex2, weight))
        self.graph[vertex2].append((vertex1, weight))

    def get_neighbors(self, vertex):
        return self.graph[vertex]

    def get_vertex(self, vertex):
        return self.graph[vertex]

    def get_vertices(self):
        return list(self.graph.keys())

    def get_edges(self):
        return list(self.graph.values())

# Create a graph from the json content graph1 = Graph() for key, value in json_content.items(): graph1.add_vertex(key)
graph1 = Graph() 
for key, value in json_content.items(): 
    graph1.add_vertex(key)

# Connect every city to every other city with the distance as the weight
# for key1, value1 in json_content.items():
#     for key2, value2 in json_content.items():
#         if key1 != key2:
#             lat1, lon1 = float(value1["lat"]), float(value1["long"])
#             lat2, lon2 = float(value2["lat"]), float(value2["long"])
#             distance = haversine(lat1, lon1, lat2, lon2)
#             graph1.add_edge(key1, key2, distance)

# Connect only nearby cities (e.g., within 500 km)
MAX_DISTANCE_KM = 500.0
for key1, value1 in json_content.items():
    for key2, value2 in json_content.items():
        if key1 != key2:
            lat1, lon1 = float(value1["lat"]), float(value1["long"])
            lat2, lon2 = float(value2["lat"]), float(value2["long"])
            distance = haversine(lat1, lon1, lat2, lon2)
            if distance <= MAX_DISTANCE_KM:  # only connect close capitals
                graph1.add_edge(key1, key2, distance)

import heapq
def dijkstra(graph, start_vertex, end_vertex):
    pq = [(0, start_vertex)]
    distances = {vertex: float('inf') for vertex in graph.graph}
    previous = {vertex: None for vertex in graph.graph}
    distances[start_vertex] = 0
    visited = set()

    while pq:
        (current_distance, current_vertex) = heapq.heappop(pq)
        if current_vertex in visited:
            continue
        visited.add(current_vertex)

        if current_vertex == end_vertex:
            break

        for neighbor, weight in graph.get_neighbors(current_vertex):
            distance = current_distance + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous[neighbor] = current_vertex
                heapq.heappush(pq, (distance, neighbor))
    
    # Reconstruct the path
    path = []
    vertex = end_vertex
    while vertex:
        path.insert(0, vertex)
        vertex = previous[vertex]
    return distances[end_vertex], path

# ----------------- RUN DIJKSTRA EXAMPLE -----------------

# Example: find shortest path between New York and Los Angeles
start_city = "New York"
end_city = "Washington"

# Use the keys from JSON to find cities keys
start_key = None
end_key = None
for key, value in json_content.items():
    if value["name"] == start_city:
        start_key = key
    elif value["name"] == end_city:
        end_key = key

if start_key and end_key:
    shortest_distance, path = dijkstra(graph1, start_key, end_key)
    print("--------------------------------")
    print(f"Shortest path from {start_city} to {end_city}:")
   
    for node in path:
        print(f" -> {json_content[node]['name']}")
    print(f"Total distance: {shortest_distance:.2f} km")
else:
    print("Start or end city not found in JSON data.")