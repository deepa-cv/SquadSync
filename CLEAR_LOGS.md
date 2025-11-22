# How to Clear Docker Logs

## Method 1: Truncate Log File (Recommended)

Clear logs by truncating the log file:

```bash
# Clear logs for the specific container
sudo truncate -s 0 $(docker inspect --format='{{.LogPath}}' squadsync-service)

# Or using container ID
sudo truncate -s 0 $(docker inspect --format='{{.LogPath}}' 49be98202383)
```

## Method 2: Using Docker Compose (Simple)

Stop and remove the container, then restart (this clears logs):

```bash
docker-compose down
docker-compose up -d
```

**Note:** This will clear logs but also restart the service.

## Method 3: Clear All Docker Logs

Clear logs for all containers:

```bash
# Find and truncate all log files
sudo find /var/lib/docker/containers/ -name "*.log" -exec truncate -s 0 {} \;
```

## Method 4: View Only New Logs (Don't Clear, Just See Fresh)

Instead of clearing, just view logs from now:

```bash
# View only new logs (from this point forward)
docker-compose logs -f --since 0s
```

## Quick Command

For your specific service, use:

```bash
sudo truncate -s 0 $(docker inspect --format='{{.LogPath}}' squadsync-service)
```

Then verify:
```bash
docker-compose logs --tail=5
```

