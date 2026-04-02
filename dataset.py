import os
import numpy as np
import pandas as pd
from itertools import combinations
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Parameters
NUM_NODES = 30
NUM_EDGES = random.randint(80, 100)
NODE_TYPES = ['hospital', 'residential', 'commercial', 'traffic_signal']
TRAFFIC_LEVELS = ['low', 'medium', 'high']
ROAD_TYPES = ['highway', 'main_road', 'street']
ROAD_SPEEDS = {'highway': 80, 'main_road': 50, 'street': 30}  # km/h

# 1. Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# 2. Generate nodes
nodes = []
for node_id in range(1, NUM_NODES + 1):
    x = np.random.uniform(0, 100)
    y = np.random.uniform(0, 100)
    location_type = np.random.choice(NODE_TYPES)
    nodes.append([node_id, x, y, location_type])

nodes_df = pd.DataFrame(nodes, columns=['node_id', 'x_coord', 'y_coord', 'location_type'])
nodes_df.to_csv('data/nodes.csv', index=False)

# 3. Generate all possible edges (no self-loops)
all_possible_edges = list(combinations(range(1, NUM_NODES + 1), 2))
random.shuffle(all_possible_edges)

# 4. Ensure graph is connected using a random spanning tree
edges = []
connected = set()
remaining = set(range(1, NUM_NODES + 1))
current = remaining.pop()
connected.add(current)

while remaining:
    next_node = remaining.pop()
    connect_to = random.choice(list(connected))
    edges.append((connect_to, next_node))
    connected.add(next_node)

# 5. Add random extra edges to reach desired number
extra_edges_needed = NUM_EDGES - len(edges)
unused_edges = [e for e in all_possible_edges if e not in edges and (e[1], e[0]) not in edges]
extra_edges = random.sample(unused_edges, extra_edges_needed)
edges.extend(extra_edges)

# 6. Build edge data
edge_rows = []
for edge_id, (src, dst) in enumerate(edges, 1):
    src_row = nodes_df.loc[nodes_df['node_id'] == src].iloc[0]
    dst_row = nodes_df.loc[nodes_df['node_id'] == dst].iloc[0]
    # Euclidean distance
    distance = np.sqrt((src_row['x_coord'] - dst_row['x_coord'])**2 + (src_row['y_coord'] - dst_row['y_coord'])**2)
    traffic = np.random.choice(TRAFFIC_LEVELS, p=[0.5, 0.3, 0.2])  # more low/medium traffic
    road_type = np.random.choice(ROAD_TYPES, p=[0.2, 0.5, 0.3])    # more main roads
    speed = ROAD_SPEEDS[road_type]
    # Traffic factor
    if traffic == 'low':
        factor = 1.0
    elif traffic == 'medium':
        factor = 1.2
    else:
        factor = 1.5
    # Travel time in minutes
    travel_time = (distance / speed) * 60 * factor
    edge_rows.append([edge_id, src, dst, round(distance, 2), traffic, road_type, round(travel_time, 2)])

edges_df = pd.DataFrame(edge_rows, columns=[
    'edge_id', 'source_node', 'destination_node', 'distance',
    'traffic_level', 'road_type', 'travel_time'
])
edges_df.to_csv('data/edges.csv', index=False)

print("✅ Dataset generated and saved to data/nodes.csv and data/edges.csv")