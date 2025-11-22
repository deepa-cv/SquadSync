# SquadSync GPS Monitoring Service

A Docker service that simulates GPS coordinates for 20-30 people, builds a fully connected graph for points within 30 meters of each other, monitors relative positions, and sends notifications when nodes become isolated.

## Features

- **GPS Simulation**: Generates and simulates GPS coordinates for 20-30 people
- **Proximity Graph**: Builds a fully connected graph for people within 30 meters of each other
- **Real-time Monitoring**: Continuously monitors relative positions
- **Dynamic Updates**: GPS coordinates update every 1 minute
- **Isolation Detection**: Detects when any person is not within 30 meters of any other person
- **Notifications**: Sends notifications to all connected nodes when isolation is detected

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Build and start the service
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the service
docker-compose down
```

### Using Docker directly

```bash
# Build the image
docker build -t squadsync-service .

# Run the container
docker run -d -p 8000:8000 \
  -e NUM_PEOPLE=25 \
  -e PROXIMITY_THRESHOLD=30 \
  -e UPDATE_INTERVAL=60 \
  --name squadsync-service squadsync-service

# View logs
docker logs -f squadsync-service

# Stop the container
docker stop squadsync-service
docker rm squadsync-service
```

## Configuration

Environment variables:

- `NUM_PEOPLE` (default: 25): Number of people to simulate (20-30 recommended)
- `PROXIMITY_THRESHOLD` (default: 30): Distance threshold in meters
- `UPDATE_INTERVAL` (default: 60): GPS update interval in seconds
- `PORT` (default: 8000): Service port

## API Endpoints

### `GET /`
Service information and status

### `GET /health`
Health check endpoint

### `GET /people`
Get all people with their current GPS coordinates

### `GET /graph`
Get complete graph information including edges and adjacency list

### `GET /graph/stats`
Get graph statistics (nodes, edges, isolated nodes, connected components)

### `GET /person/<person_id>`
Get specific person details including neighbors and isolation status

### `GET /notifications`
Get notification history

### `POST /update`
Manually trigger GPS update and proximity check

## How It Works

1. **Initialization**: Creates 20-30 people with random GPS coordinates near a center point
2. **Graph Building**: Builds a graph where edges connect people within 30 meters
3. **Scheduled Updates**: Every minute:
   - Updates GPS coordinates for all people (simulates movement)
   - Rebuilds the proximity graph
   - Checks for isolated nodes (nodes with no neighbors)
4. **Notifications**: When an isolated node is detected:
   - Sends notification to all connected nodes
   - Logs the alert
   - Stores notification in history

## Example Usage

```bash
# Get all people
curl http://localhost:8000/people

# Get graph statistics
curl http://localhost:8000/graph/stats

# Get notifications
curl http://localhost:8000/notifications

# Get specific person
curl http://localhost:8000/person/1

# Manually trigger update
curl -X POST http://localhost:8000/update
```

## Architecture

- **gps_simulator.py**: Handles GPS coordinate generation and simulation
- **graph_builder.py**: Builds and maintains the proximity graph using NetworkX
- **notification_service.py**: Manages notifications for isolated nodes
- **app.py**: Flask API and scheduled task management

## Dependencies

- Flask: Web framework
- NetworkX: Graph data structure and algorithms
- Geopy: GPS distance calculations (Haversine formula)
- APScheduler: Scheduled task management

