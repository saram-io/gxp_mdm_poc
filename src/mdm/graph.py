
from .store import store
import networkx as nx

def build_graph():
    G = nx.DiGraph()
    for sys_id, sys in store.systems.items():
        G.add_node(sys_id, **sys)
    for flow in store.flows:
        G.add_edge(flow['source_system_id'], flow['target_system_id'], **flow)
    return G

def blast_radius(system_id: str, depth=3):
    G = build_graph()
    if system_id not in G:
        return []
    # Get all reachable nodes within depth
    paths = nx.single_source_shortest_path_length(G, system_id, cutoff=depth)
    result = []
    for node, dist in paths.items():
        if node == system_id: continue
        sys = store.get_system(node)
        if sys:
            result.append({"system": sys, "distance": dist, "gxp_impact": sys['gxp_impact']})
    return result
