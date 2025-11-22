# SquadSync GPS Simulation - Complete Guide

This guide provides step-by-step instructions to run the GPS coordinate simulation service that monitors 20-30 people, builds proximity graphs, and sends notifications for isolated nodes.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Starting Docker Desktop](#starting-docker-desktop)
3. [Building and Running the Service](#building-and-running-the-service)
4. [Verifying the Service is Running](#verifying-the-service-is-running)
5. [Testing the API Endpoints](#testing-the-api-endpoints)
6. [Monitoring the Simulation](#monitoring-the-simulation)
7. [Understanding the Output](#understanding-the-output)
8. [Stopping the Service](#stopping-the-service)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- **Docker Desktop** installed on your Mac
- **Terminal** access
- **curl** (usually pre-installed on macOS)
- **Python 3** (for JSON formatting, usually pre-installed)

---

## Starting Docker Desktop

### Step 1: Launch Docker Desktop

**Option A: Using Spotlight**
1. Press `Cmd + Space` to open Spotlight
2. Type "Docker" and press Enter
3. Docker Desktop will launch

**Option B: Using Finder**
1. Open Finder
2. Go to Applications folder
3. Find and double-click "Docker"

**Option C: Using Terminal**
```bash
open -a Docker
```

### Step 2: Wait for Docker to Start

- Look for the Docker whale icon in your menu bar (top right)
- Wait until the icon stops animating
- Hover over the icon - it should say "Docker Desktop is running"

### Step 3: Verify Docker is Running

Open a terminal and run:
```bash
docker ps
```

**Expected Output:**
```
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

If you see this (even if empty), Docker is running! 

If you see an error, wait a bit longer and try again.

---

## Building and Running the Service

### Step 1: Navigate to Project Directory

```bash
cd /Users/deepacv/Academic/SquadSync
```

### Step 2: Build the Docker Image

```bash
docker-compose build
```

**Expected Output:**
- You'll see Docker downloading base images and installing dependencies
- This may take 2-5 minutes on first run
- Look for "Built" message at the end

### Step 3: Start the Service

```bash
docker-compose up -d
```

**Expected Output:**
```
Network squadsync_default  Creating
Network squadsync_default  Created
Container squadsync-service  Creating
Container squadsync-service  Created
Container squadsync-service  Starting
Container squadsync-service  Started
```

The `-d` flag runs the service in detached mode (in the background).

---

## Verifying the Service is Running

### Step 1: Check Container Status

```bash
docker-compose ps
```

**Expected Output:**
```
NAME                COMMAND             SERVICE             STATUS              PORTS
squadsync-service   "python app.py"     squadsync           Up 30 seconds       0.0.0.0:8000->8000/tcp
```

### Step 2: Check Service Logs

```bash
docker-compose logs --tail=20
```

**Expected Output:**
You should see:
```
INFO:__main__:Starting SquadSync GPS Monitoring Service
INFO:__main__:Number of people: 25
INFO:__main__:Proximity threshold: 30.0 meters
INFO:__main__:Update interval: 60 seconds
INFO:__main__:Updating GPS coordinates for all people...
INFO:__main__:Rebuilding proximity graph...
INFO:__main__:Checking for isolated nodes...
 * Running on http://0.0.0.0:8000
```

### Step 3: Test Health Endpoint

```bash
curl http://localhost:8000/health | python3 -m json.tool
```

**Expected Output:**
```json
{
    "service": "SquadSync",
    "status": "healthy"
}
```

---

## Testing the API Endpoints

### 1. Service Information

```bash
curl http://localhost:8000/ | python3 -m json.tool
```

**Expected Output:**
```json
{
    "service": "SquadSync GPS Monitoring Service",
    "status": "running",
    "num_people": 25,
    "proximity_threshold_meters": 30.0,
    "update_interval_seconds": 60
}
```

### 2. Get All People with GPS Coordinates

```bash
curl http://localhost:8000/people | python3 -m json.tool
```

**Expected Output:**
```json
{
    "count": 25,
    "people": [
        {
            "id": 1,
            "name": "Person_1",
            "latitude": 37.7749,
            "longitude": -122.4194
        },
        ...
    ]
}
```

### 3. Get Graph Statistics

```bash
curl http://localhost:8000/graph/stats | python3 -m json.tool
```

**Expected Output:**
```json
{
    "total_nodes": 25,
    "total_edges": 150,
    "isolated_nodes": [],
    "num_isolated": 0,
    "connected_components": 1,
    "largest_component_size": 25
}
```

**Understanding the Stats:**
- `total_nodes`: Number of people (25)
- `total_edges`: Number of connections (people within 30m of each other)
- `isolated_nodes`: List of person IDs not within 30m of anyone
- `num_isolated`: Count of isolated people
- `connected_components`: Number of separate groups
- `largest_component_size`: Size of the largest connected group

### 4. Get Complete Graph Structure

```bash
curl http://localhost:8000/graph | python3 -m json.tool
```

This shows:
- Graph statistics
- All edges (connections between people)
- Adjacency list (who is connected to whom)

### 5. Get Specific Person Details

```bash
curl http://localhost:8000/person/1 | python3 -m json.tool
```

**Expected Output:**
```json
{
    "person": {
        "id": 1,
        "name": "Person_1",
        "latitude": 37.7749,
        "longitude": -122.4194
    },
    "neighbors": [2, 3, 5, 7],
    "is_isolated": false,
    "num_neighbors": 4
}
```

### 6. Get Notification History

**Get all notifications:**
```bash
curl http://localhost:8000/notifications | python3 -m json.tool
```

**Get only the latest notification:**
```bash
curl "http://localhost:8000/notifications?latest=true" | python3 -m json.tool
```

**Get limited number of notifications:**
```bash
curl "http://localhost:8000/notifications?limit=5" | python3 -m json.tool
```

**Expected Output (all notifications):**
```json
{
    "notifications": [
        {
            "timestamp": "2024-11-22T23:00:00",
            "isolated_person": {
                "id": 7,
                "name": "Person_7",
                "latitude": 37.7750,
                "longitude": -122.4195
            },
            "notified_persons": [1, 2, 3, 4, 5, 6, 8, ...],
            "message": "ALERT: Person_7 (ID: 7) is not within 30 meters of any other person!"
        }
    ],
    "total_notifications": 1
}
```

**Expected Output (latest only):**
```json
{
    "notification": {
        "timestamp": "2024-11-22T23:00:00",
        "isolated_person": {
            "id": 7,
            "name": "Person_7",
            "latitude": 37.7750,
            "longitude": -122.4195
        },
        "notified_persons": [1, 2, 3, 4, 5, 6, 8, ...],
        "message": "ALERT: Person_7 (ID: 7) is not within 30 meters of any other person!"
    },
    "total_notifications": 1,
    "has_notifications": true
}
```

### 7. Manually Trigger GPS Update

```bash
curl -X POST http://localhost:8000/update | python3 -m json.tool
```

This manually triggers:
- GPS coordinate update
- Graph rebuild
- Isolation check

**Expected Output:**
```json
{
    "message": "GPS coordinates updated and proximity checked",
    "graph_stats": {...},
    "current_iteration": 5,
    "is_final_iteration": false
}
```

### 8. Get Loop Status

```bash
curl http://localhost:8000/loop/status | python3 -m json.tool
```

**Expected Output:**
```json
{
    "current_iteration": 7,
    "total_iterations": 10,
    "is_final_iteration": false,
    "iterations_remaining": 3,
    "num_out_of_range": 3
}
```

### 9. Reset Loop Counter

```bash
curl -X POST http://localhost:8000/loop/reset | python3 -m json.tool
```

This resets the loop counter to 0, useful for testing.

### 10. Start Manual Loop (5 Iterations)

```bash
curl -X POST http://localhost:8000/loop/start | python3 -m json.tool
```

**This is the main trigger endpoint!** It starts a manual loop that:
- Runs for exactly 5 iterations
- Updates GPS every 15 seconds (UPDATE_INTERVAL)
- Forces 2-3 people out of range in the final (5th) iteration
- Automatically stops after completion

**Expected Output:**
```json
{
    "message": "Manual loop started - will run for 5 iterations",
    "iterations": 5,
    "update_interval_seconds": 15,
    "estimated_duration_seconds": 60
}
```

**What Happens:**
1. Iterations 1-4: Normal GPS updates
2. Iteration 5: 2-3 random people are forced out of range
3. Notifications are sent when isolation is detected
4. Loop stops automatically

**Note:** If a loop is already running, you'll get a 409 error. Check status first.

### 11. Stop Manual Loop

```bash
curl -X POST http://localhost:8000/loop/stop | python3 -m json.tool
```

Stops the currently running manual loop (if any).

---

## Monitoring the Simulation

### Real-Time Log Monitoring

Watch the service logs in real-time:

```bash
docker-compose logs -f
```

**What You'll See:**
- Every 60 seconds: GPS updates and graph rebuilds
- When isolation detected: Warning messages with notifications
- API requests: HTTP access logs

**Press `Ctrl+C` to stop watching logs**

### Monitor Graph Statistics

Watch graph stats update every 5 seconds:

```bash
watch -n 5 'curl -s http://localhost:8000/graph/stats | python3 -m json.tool'
```

**Press `Ctrl+C` to stop**

### Monitor Notifications

Watch for new notifications (all):

```bash
watch -n 5 'curl -s http://localhost:8000/notifications | python3 -m json.tool'
```

Watch only the latest notification:

```bash
watch -n 5 'curl -s "http://localhost:8000/notifications?latest=true" | python3 -m json.tool'
```

### Monitor People Positions

Watch people's GPS coordinates change:

```bash
watch -n 10 'curl -s http://localhost:8000/people | python3 -m json.tool | head -40'
```

---

## Understanding the Output

### Manual Loop Operation

**When you trigger `POST /loop/start`, you'll see:**

**Iterations 1-4 (Normal Updates):**
```
INFO:__main__:=== Starting manual loop for 5 iterations ===
INFO:__main__:Manual loop iteration 1/5
INFO:__main__:Iteration 1/5: Updating GPS coordinates for all people...
INFO:__main__:Rebuilding proximity graph...
INFO:__main__:Checking for isolated nodes...
INFO:__main__:All nodes are within proximity threshold
```

**Iteration 5 (Final - Out-of-Range Trigger):**
```
INFO:__main__:Manual loop iteration 5/5
WARNING:__main__:=== FINAL ITERATION (5/5) ===
WARNING:__main__:Forcing 3 random people out of range...
INFO:__main__:Rebuilding proximity graph...
INFO:__main__:Checking for isolated nodes...
WARNING:notification_service:NOTIFICATION: ALERT: Person_7 (ID: 7) is not within 30 meters of any other person!
WARNING:__main__:Sent 3 notification(s) about isolated nodes
INFO:__main__:=== Manual loop completed after 5 iterations ===
```

**After completion, the service waits for the next manual trigger.**

### When Isolation is Detected

**You'll see warnings:**
```
WARNING:notification_service:NOTIFICATION: ALERT: Person_7 (ID: 7) is not within 30 meters of any other person!
INFO:notification_service:Notified 24 connected persons: [1, 2, 3, 4, 5, 6, 8, 9, ...]
WARNING:__main__:Sent 1 notification(s) about isolated nodes
```

### Graph States

**Fully Connected (All within 30m):**
- `num_isolated`: 0
- `connected_components`: 1
- `largest_component_size`: 25

**Partially Connected:**
- `num_isolated`: > 0
- `connected_components`: > 1
- `isolated_nodes`: List of person IDs

**Fully Isolated (Everyone separated):**
- `num_isolated`: 25
- `total_edges`: 0
- `connected_components`: 0

---

## Stopping the Service

### Stop the Service (Keeps Container)

```bash
docker-compose stop
```

### Stop and Remove Container

```bash
docker-compose down
```

### Stop and Remove Everything (Including Volumes)

```bash
docker-compose down -v
```

---

## Troubleshooting

### Issue: "Cannot connect to Docker daemon"

**Solution:**
1. Make sure Docker Desktop is running
2. Check menu bar for Docker icon
3. Wait 1-2 minutes for Docker to fully start
4. Run `docker ps` to verify

### Issue: Port 8000 already in use

**Solution:**
1. Find what's using the port:
   ```bash
   lsof -i :8000
   ```
2. Stop the conflicting service, OR
3. Change port in `docker-compose.yml`:
   ```yaml
   ports:
     - "8001:8000"  # Use 8001 instead
   ```

### Issue: Service not responding

**Solution:**
1. Check if container is running:
   ```bash
   docker-compose ps
   ```
2. Check logs for errors:
   ```bash
   docker-compose logs
   ```
3. Restart the service:
   ```bash
   docker-compose restart
   ```

### Issue: Build fails

**Solution:**
1. Check internet connection
2. Try rebuilding:
   ```bash
   docker-compose build --no-cache
   ```
3. Check Docker has enough resources (Settings > Resources)

### Issue: No notifications appearing

**This is normal if:**
- All people are within 30 meters of each other
- The graph is fully connected

**To test notifications:**
- Wait for GPS coordinates to drift apart naturally
- Or manually trigger update: `curl -X POST http://localhost:8000/update`

### Issue: Container keeps restarting

**Solution:**
1. Check logs for errors:
   ```bash
   docker-compose logs
   ```
2. Check container status:
   ```bash
   docker-compose ps
   ```
3. Rebuild if needed:
   ```bash
   docker-compose up -d --build
   ```

---

## Quick Reference Commands

```bash
# Start service
docker-compose up -d

# View logs
docker-compose logs -f

# Stop service
docker-compose down

# Restart service
docker-compose restart

# Rebuild and restart
docker-compose up -d --build

# Check status
docker-compose ps

# Test health
curl http://localhost:8000/health

# Get graph stats
curl http://localhost:8000/graph/stats | python3 -m json.tool

# Get all people
curl http://localhost:8000/people | python3 -m json.tool

# Get all notifications
curl http://localhost:8000/notifications | python3 -m json.tool

# Get only latest notification
curl "http://localhost:8000/notifications?latest=true" | python3 -m json.tool

# Check loop status
curl http://localhost:8000/loop/status | python3 -m json.tool

# Start manual loop (5 iterations)
curl -X POST http://localhost:8000/loop/start | python3 -m json.tool

# Reset loop
curl -X POST http://localhost:8000/loop/reset | python3 -m json.tool
```

---

## Configuration

You can modify the simulation by editing `docker-compose.yml`:

```yaml
environment:
  - NUM_PEOPLE=25          # Number of people (20-30)
  - PROXIMITY_THRESHOLD=30 # Distance threshold in meters
  - UPDATE_INTERVAL=15      # Update frequency in seconds (default: 5)
  - LOOP_ITERATIONS=5    # Number of iterations before forcing out-of-range (default: 10)
  - NUM_OUT_OF_RANGE=3     # Number of people to force out of range in final iteration (2-3)
```

**Loop Behavior:**
- The service runs **manually** - no automatic loops
- Use `POST /loop/start` to trigger a loop
- Each manual loop runs for **5 iterations**
- Every `UPDATE_INTERVAL` seconds (default: 15), GPS coordinates update
- In the **final iteration** (5th), `NUM_OUT_OF_RANGE` (default: 3) random people are forced out of range
- This triggers notifications to all connected nodes
- After 5 iterations, the loop **automatically stops**
- You can trigger a new loop anytime with `POST /loop/start`

After changing, rebuild:
```bash
docker-compose up -d --build
```

---

## Next Steps

Once the simulation is running:

1. **Monitor the logs** to see GPS updates every minute
2. **Check graph stats** to see connectivity changes
3. **Watch for notifications** when people become isolated
4. **Experiment** with different configurations
5. **Analyze** the graph structure and connectivity patterns

---

## Support

If you encounter issues not covered here:

1. Check Docker Desktop is running
2. Review the logs: `docker-compose logs`
3. Verify the service is responding: `curl http://localhost:8000/health`
4. Try restarting: `docker-compose restart`

---

**Happy Simulating! 🚀**

