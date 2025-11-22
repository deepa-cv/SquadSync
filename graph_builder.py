import networkx as nx
from typing import List, Set, Dict
from gps_simulator import Person, GPSSimulator

class ProximityGraph:
    def __init__(self, simulator: GPSSimulator, proximity_threshold: float = 30.0):
        """
        Build and maintain a graph of people within proximity threshold
        proximity_threshold: distance in meters
        """
        self.simulator = simulator
        self.proximity_threshold = proximity_threshold
        self.graph = nx.Graph()
        self.build_graph()
    
    def build_graph(self):
        """Build fully connected graph for people within proximity threshold"""
        self.graph.clear()
        people = self.simulator.get_all_people()
        
        # Add all nodes
        for person in people:
            self.graph.add_node(person.id, person=person)
        
        # Add edges for people within proximity threshold
        for i, person1 in enumerate(people):
            for person2 in people[i+1:]:
                distance = self.simulator.calculate_distance(person1, person2)
                if distance <= self.proximity_threshold:
                    self.graph.add_edge(person1.id, person2.id, weight=distance)
    
    def get_isolated_nodes(self) -> List[int]:
        """Find nodes that are not within proximity threshold of any other node"""
        isolated = []
        people = self.simulator.get_all_people()
        
        for person in people:
            # Check if this person has any neighbors in the graph
            if person.id not in self.graph.nodes():
                isolated.append(person.id)
            elif self.graph.degree(person.id) == 0:
                isolated.append(person.id)
        
        return isolated
    
    def get_connected_components(self) -> List[Set[int]]:
        """Get all connected components in the graph"""
        return list(nx.connected_components(self.graph))
    
    def get_neighbors(self, person_id: int) -> List[int]:
        """Get neighbors of a person within proximity threshold"""
        if person_id in self.graph:
            return list(self.graph.neighbors(person_id))
        return []
    
    def get_graph_stats(self) -> Dict:
        """Get statistics about the graph"""
        isolated = self.get_isolated_nodes()
        components = self.get_connected_components()
        
        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "isolated_nodes": isolated,
            "num_isolated": len(isolated),
            "connected_components": len(components),
            "largest_component_size": max([len(c) for c in components]) if components else 0
        }

