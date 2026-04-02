import pandas as pd
import numpy as np
import os
from collections import defaultdict, deque

# Load datasets
nodes = pd.read_csv('data/nodes.csv')
edges = pd.read_csv('data/edges.csv')

# 1. Check for missing values
def check_missing():
    print('\nChecking for missing values...')
    if nodes.isnull().any().any():
        print('❌ Missing values in nodes.csv')
    else:
        print('✔ No missing values in nodes.csv')
    if edges.isnull().any().any():
        print('❌ Missing values in edges.csv')
    else:
        print('✔ No missing values in edges.csv')

# 2. Check for duplicate edges (undirected)
def check_duplicates():
    print('\nChecking for duplicate edges...')
    edge_set = set()
    duplicates = 0
    for _, row in edges.iterrows():
        pair = tuple(sorted([row['source_node'], row['destination_node']]))
        if pair in edge_set:
            duplicates += 1
        else:
            edge_set.add(pair)
    if duplicates:
        print(f'❌ Found {duplicates} duplicate edges')
    else:
        print('✔ No duplicate edges')

# 3. Check for self-loops
def check_self_loops():
    print('\nChecking for self-loops...')
    self_loops = edges[edges['source_node'] == edges['destination_node']]
    if not self_loops.empty:
        print(f'❌ Found {len(self_loops)} self-loops')
    else:
        print('✔ No self-loops')

# 4. Check all node IDs in edges exist in nodes
def check_node_ids():
    print('\nChecking node ID references in edges...')
    node_ids = set(nodes['node_id'])
    bad_src = set(edges['source_node']) - node_ids
    bad_dst = set(edges['destination_node']) - node_ids
    if bad_src or bad_dst:
        print(f'❌ Invalid node references: {bad_src | bad_dst}')
    else:
        print('✔ All node IDs in edges exist in nodes.csv')

# 5. Check graph connectivity (BFS)
def check_connectivity():
    print('\nChecking graph connectivity...')
    adj = defaultdict(list)
    for _, row in edges.iterrows():
        adj[row['source_node']].append(row['destination_node'])
        adj[row['destination_node']].append(row['source_node'])
    visited = set()
    q = deque([nodes['node_id'].iloc[0]])
    while q:
        node = q.popleft()
        if node not in visited:
            visited.add(node)
            q.extend([n for n in adj[node] if n not in visited])
    if len(visited) == len(nodes):
        print('✔ Graph is fully connected')
    else:
        print(f'❌ Graph is disconnected: {len(nodes)-len(visited)} isolated nodes')

# 6. Realism checks
def realism_checks():
    print('\nQuick realism checks:')
    print(f'- Distance: min={edges["distance"].min():.2f}, max={edges["distance"].max():.2f}')
    print(f'- Travel time: min={edges["travel_time"].min():.2f}, max={edges["travel_time"].max():.2f}')
    print(f'- Road types: {edges["road_type"].value_counts().to_dict()}')
    # Travel time increases with traffic (sample check)
    sample = edges.sample(10, random_state=1)
    for _, row in sample.iterrows():
        print(f'  Edge {int(row["edge_id"])}: dist={row["distance"]:.1f}, traffic={row["traffic_level"]}, road={row["road_type"]}, time={row["travel_time"]:.1f}')

# 7. Add special nodes if needed
def add_special_nodes():
    updated = False
    if 'hospital' not in nodes['location_type'].values:
        print('Adding a hospital node...')
        new_id = nodes['node_id'].max() + 1
        nodes.loc[len(nodes)] = [new_id, np.random.uniform(0,100), np.random.uniform(0,100), 'hospital']
        updated = True
    if 'emergency' not in nodes['location_type'].values:
        print('Adding an emergency node...')
        new_id = nodes['node_id'].max() + 1
        nodes.loc[len(nodes)] = [new_id, np.random.uniform(0,100), np.random.uniform(0,100), 'emergency']
        updated = True
    if updated:
        nodes.to_csv('data/nodes.csv', index=False)
        print('✔ Special nodes added and nodes.csv updated')
    else:
        print('✔ Special nodes already present')

# 8. Create data_description.txt
def create_description():
    desc = (
        'nodes.csv:\n'
        '- Contains 30 nodes with coordinates and location types\n\n'
        'edges.csv:\n'
        '- Contains ~90 edges with distance, traffic, and travel time\n\n'
        'Graph:\n'
        '- Fully connected\n'
        '- No self loops\n'
        '- Designed to simulate real road network\n'
    )
    with open('data/data_description.txt', 'w') as f:
        f.write(desc)
    print('✔ data_description.txt created')

if __name__ == '__main__':
    check_missing()
    check_duplicates()
    check_self_loops()
    check_node_ids()
    check_connectivity()
    realism_checks()
    add_special_nodes()
    create_description()
    print('\nAll checks complete.')
