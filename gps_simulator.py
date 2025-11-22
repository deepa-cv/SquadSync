import random
import math
from typing import List, Tuple, Dict
from dataclasses import dataclass
from geopy.distance import geodesic

@dataclass
class Person:
    id: int
    latitude: float
    longitude: float
    name: str = None

    def __post_init__(self):
        if self.name is None:
            self.name = f"Person_{self.id}"

class GPSSimulator:
    def __init__(self, num_people: int = 25, center_lat: float = 37.7749, center_lon: float = -122.4194):
        """
        Initialize GPS simulator with a center point (default: San Francisco)
        """
        self.num_people = num_people
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.people: Dict[int, Person] = {}
        self.initialize_people()
    
    def initialize_people(self):
        """Initialize people with random GPS coordinates near the center point"""
        for i in range(1, self.num_people + 1):
            # Generate coordinates within ~100m radius of center
            lat_offset = random.uniform(-0.0009, 0.0009)  # ~100m
            lon_offset = random.uniform(-0.0009, 0.0009)  # ~100m
            
            person = Person(
                id=i,
                latitude=self.center_lat + lat_offset,
                longitude=self.center_lon + lon_offset,
                name=f"Person_{i}"
            )
            self.people[i] = person
    
    def update_positions(self, force_out_of_range: bool = False, num_out_of_range: int = 2):
        """
        Update GPS coordinates for all people (simulate movement)
        
        Args:
            force_out_of_range: If True, force some people out of range
            num_out_of_range: Number of people to force out of range (2-3)
        """
        if force_out_of_range:
            # Force 2-3 random people to move far away (out of 30m range)
            people_list = list(self.people.values())
            selected_people = random.sample(people_list, min(num_out_of_range, len(people_list)))
            
            for person in selected_people:
                # Move them far away (at least 50m from center to ensure isolation)
                # This ensures they'll be more than 30m from others
                large_movement_lat = random.uniform(-0.002, 0.002)  # ~200m movement
                large_movement_lon = random.uniform(-0.002, 0.002)
                
                person.latitude = self.center_lat + large_movement_lat
                person.longitude = self.center_lon + large_movement_lon
                
            # Update remaining people normally
            remaining_people = [p for p in people_list if p not in selected_people]
            for person in remaining_people:
                movement_lat = random.uniform(-0.0005, 0.0005)  # ~50m movement
                movement_lon = random.uniform(-0.0005, 0.0005)
                
                person.latitude += movement_lat
                person.longitude += movement_lon
        else:
            # Normal movement for all people
            for person in self.people.values():
                # Move each person by a small random amount (simulating walking)
                movement_lat = random.uniform(-0.0005, 0.0005)  # ~50m movement
                movement_lon = random.uniform(-0.0005, 0.0005)
                
                person.latitude += movement_lat
                person.longitude += movement_lon
    
    def get_all_people(self) -> List[Person]:
        """Get list of all people"""
        return list(self.people.values())
    
    def get_person(self, person_id: int) -> Person:
        """Get a specific person by ID"""
        return self.people.get(person_id)
    
    def reset_all_to_center(self):
        """Reset all people back to center area (within range of each other)"""
        for person in self.people.values():
            # Reset to random position near center (within ~15m radius to ensure all within 30m of each other)
            # Using smaller radius ensures max distance between any two people is ~30m
            lat_offset = random.uniform(-0.00014, 0.00014)  # ~15m radius
            lon_offset = random.uniform(-0.00014, 0.00014)  # ~15m radius
            
            person.latitude = self.center_lat + lat_offset
            person.longitude = self.center_lon + lon_offset
    
    @staticmethod
    def calculate_distance(person1: Person, person2: Person) -> float:
        """Calculate distance between two people in meters using Haversine formula"""
        point1 = (person1.latitude, person1.longitude)
        point2 = (person2.latitude, person2.longitude)
        return geodesic(point1, point2).meters

