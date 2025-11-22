# Quick Start Guide

## Option 1: Run Locally (Easiest - No Docker Needed)

### Step 1: Start the Service

Open a terminal and run:

```bash
cd /Users/deepacv/Academic/SquadSync
./start.sh
```

The service will start on `http://localhost:8000`

### Step 2: Test the Service (in a new terminal)

```bash
# Health check
curl http://localhost:8000/health

# See all people
curl http://localhost:8000/people | python3 -m json.tool

# Check graph statistics
curl http://localhost:8000/graph/stats | python3 -m json.tool

# View notifications
curl http://localhost:8000/notifications | python3 -m json.tool
```

### Step 3: Watch the Logs

In the terminal where you ran `./start.sh`, you'll see:
- Service starting up
- GPS coordinates updating every 60 seconds
- Graph being rebuilt
- Notifications when someone is isolated

---

## Option 2: Use Docker (If Docker Desktop is Running)

### Step 1: Start Docker Desktop
- Open Docker Desktop application
- Wait until it shows "Docker Desktop is running"

### Step 2: Build and Run

```bash
cd /Users/deepacv/Academic/SquadSync
docker-compose build
docker-compose up -d
docker-compose logs -f
```

### Step 3: Test

```bash
curl http://localhost:8000/health
curl http://localhost:8000/graph/stats | python3 -m json.tool
```

---

## What You Should See

### When Service Starts:
```
Starting SquadSync GPS Monitoring Service
Number of people: 25
Proximity threshold: 30.0 meters
Update interval: 60 seconds
Updating GPS coordinates for all people...
Rebuilding proximity graph...
Checking for isolated nodes...
```

### Every 60 Seconds:
```
Updating GPS coordinates for all people...
Rebuilding proximity graph...
Checking for isolated nodes...
```

### When Someone is Isolated:
```
NOTIFICATION: ALERT: Person_5 (ID: 5) is not within 30 meters of any other person!
Notified 24 connected persons: [1, 2, 3, 4, 6, 7, ...]
```

---

## Quick Test Commands

Run these while the service is running:

```bash
# Test script (runs all tests)
./test_service.sh

# Or test individually:
curl http://localhost:8000/health
curl http://localhost:8000/people | python3 -m json.tool | head -30
curl http://localhost:8000/graph/stats | python3 -m json.tool
curl http://localhost:8000/person/1 | python3 -m json.tool
curl http://localhost:8000/notifications | python3 -m json.tool
```

---

## Troubleshooting

**Port 8000 already in use?**
- Change port in `app.py` or set `export PORT=8001`

**Service not responding?**
- Check if it's running: `lsof -i :8000`
- Check logs for errors

**Dependencies missing?**
- Run: `source venv/bin/activate && pip install -r requirements.txt`

