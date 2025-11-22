# Docker Setup Instructions

## Start Docker Desktop

1. **Open Docker Desktop application** on your Mac
   - Look for Docker icon in Applications folder
   - Or search "Docker" in Spotlight (Cmd+Space)

2. **Wait for Docker to start**
   - You'll see a Docker whale icon in your menu bar
   - Wait until it shows "Docker Desktop is running"

3. **Verify Docker is running**
   ```bash
   docker ps
   ```
   If this works without errors, Docker is ready!

4. **Then run the service**
   ```bash
   docker-compose build
   docker-compose up -d
   docker-compose logs -f
   ```

## If Docker Desktop is not installed

Download from: https://www.docker.com/products/docker-desktop/

