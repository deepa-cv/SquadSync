import logging
from typing import List, Dict
from datetime import datetime
from gps_simulator import Person, GPSSimulator
from graph_builder import ProximityGraph

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self, simulator: GPSSimulator, graph: ProximityGraph):
        self.simulator = simulator
        self.graph = graph
        self.notification_history: List[Dict] = []
    
    def send_notification(self, isolated_person_id: int, notified_person_ids: List[int]):
        """Send notification to all connected nodes about an isolated node"""
        isolated_person = self.simulator.get_person(isolated_person_id)
        
        notification = {
            "timestamp": datetime.now().isoformat(),
            "isolated_person": {
                "id": isolated_person.id,
                "name": isolated_person.name,
                "latitude": isolated_person.latitude,
                "longitude": isolated_person.longitude
            },
            "notified_persons": notified_person_ids,
            "message": f"ALERT: {isolated_person.name} (ID: {isolated_person_id}) is not within 30 meters of any other person!"
        }
        
        self.notification_history.append(notification)
        
        # Log the notification
        logger.warning(f"NOTIFICATION: {notification['message']}")
        logger.info(f"Notified {len(notified_person_ids)} connected persons: {notified_person_ids}")
        
        return notification
    
    def check_and_notify_isolated_nodes(self):
        """Check for isolated nodes and send notifications"""
        isolated_nodes = self.graph.get_isolated_nodes()
        notifications_sent = []
        
        if isolated_nodes:
            # Get all people who are in range (have at least one neighbor/edge)
            # These are people who are connected to others (not isolated)
            connected_nodes = set()
            for node in self.graph.graph.nodes():
                # Only include nodes that have at least one edge (are connected to someone)
                if self.graph.graph.degree(node) > 0:
                    connected_nodes.add(node)
            
            # Exclude isolated nodes from the notified list
            connected_nodes = connected_nodes - set(isolated_nodes)
            
            # For each isolated node, notify only the connected people (not the isolated person)
            for isolated_id in isolated_nodes:
                if connected_nodes:
                    # Only notify people who are in range (have neighbors)
                    # The isolated person is NOT notified
                    notification = self.send_notification(isolated_id, list(connected_nodes))
                    notifications_sent.append(notification)
                else:
                    # If no one is connected, don't send notifications
                    logger.info(f"No connected people to notify about isolated person {isolated_id}")
        
        return notifications_sent
    
    def get_notification_history(self, limit: int = 50) -> List[Dict]:
        """Get recent notification history"""
        return self.notification_history[-limit:]

