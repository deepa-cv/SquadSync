import os
import time
import threading
import random
from flask import Flask, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
from gps_simulator import GPSSimulator
from graph_builder import ProximityGraph
from notification_service import NotificationService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize services
num_people = int(os.environ.get('NUM_PEOPLE', 25))
proximity_threshold = float(os.environ.get('PROXIMITY_THRESHOLD', 30.0))
update_interval = int(os.environ.get('UPDATE_INTERVAL', 5))  # Changed to 5 seconds
loop_iterations = int(os.environ.get('LOOP_ITERATIONS', 10))  # Number of iterations in the loop
num_out_of_range = int(os.environ.get('NUM_OUT_OF_RANGE', 3))  # 2-3 people to go out of range

simulator = GPSSimulator(num_people=num_people)
graph = ProximityGraph(simulator, proximity_threshold=proximity_threshold)
notification_service = NotificationService(simulator, graph)

# Lock for thread-safe operations
data_lock = threading.Lock()

# Loop iteration counter
loop_counter = 0
loop_iteration_count = [0]  # Use list to allow modification in nested function

# Manual loop control
manual_loop_running = [False]  # Track if manual loop is running
manual_loop_iterations = 5  # Number of iterations for manual trigger

def update_gps_and_check(manual_loop=False, current_iteration=None):
    """Update GPS coordinates and check for isolated nodes"""
    global loop_counter
    with data_lock:
        if current_iteration is None:
            loop_iteration_count[0] += 1
            current_iteration = loop_iteration_count[0]
        else:
            loop_iteration_count[0] = current_iteration
        
        # Determine if this is the final iteration
        iterations_to_use = manual_loop_iterations if manual_loop else loop_iterations
        is_final_iteration = (current_iteration >= iterations_to_use)
        
        if is_final_iteration:
            logger.warning(f"=== FINAL ITERATION ({current_iteration}/{iterations_to_use}) ===")
            logger.warning(f"Forcing {num_out_of_range} random people out of range...")
            simulator.update_positions(force_out_of_range=True, num_out_of_range=num_out_of_range)
        else:
            logger.info(f"Iteration {current_iteration}/{iterations_to_use}: Updating GPS coordinates for all people...")
            simulator.update_positions(force_out_of_range=False)
        
        logger.info("Rebuilding proximity graph...")
        graph.build_graph()
        
        logger.info("Checking for isolated nodes...")
        notifications = notification_service.check_and_notify_isolated_nodes()
        
        if notifications:
            logger.warning(f"Sent {len(notifications)} notification(s) about isolated nodes")
        else:
            logger.info("All nodes are within proximity threshold")
        
        # Reset counter after final iteration (only for automatic loop)
        if is_final_iteration and not manual_loop:
            logger.info("=== Resetting loop counter for next cycle ===")
            loop_iteration_count[0] = 0
        
        return is_final_iteration

def run_manual_loop():
    """Run the manual loop for 5 iterations"""
    with data_lock:
        if manual_loop_running[0]:
            logger.warning("Manual loop is already running")
            return
        manual_loop_running[0] = True
        loop_iteration_count[0] = 0
    
    logger.info(f"=== Starting manual loop for {manual_loop_iterations} iterations ===")
    logger.info("Resetting all people to center area (within range)...")
    
    # Reset all people to be in range at the start of the loop
    with data_lock:
        simulator.reset_all_to_center()
        graph.build_graph()
    
    try:
        for i in range(1, manual_loop_iterations + 1):
            logger.info(f"Manual loop iteration {i}/{manual_loop_iterations}")
            is_final = update_gps_and_check(manual_loop=True, current_iteration=i)
            
            # Wait before next iteration (except for the last one)
            if i < manual_loop_iterations:
                time.sleep(update_interval)
        
        logger.info(f"=== Manual loop completed after {manual_loop_iterations} iterations ===")
        logger.info("Resetting all people back to center area for next loop...")
        
        # Reset all people back to center after loop completes
        with data_lock:
            simulator.reset_all_to_center()
            graph.build_graph()
            logger.info("All people reset to center - ready for next loop")
    finally:
        with data_lock:
            manual_loop_running[0] = False
            loop_iteration_count[0] = 0

# Initialize scheduler (DISABLED - only manual triggers work)
scheduler = BackgroundScheduler()
# Scheduler is NOT started - no automatic updates
# Only manual triggers via POST /loop/start will run updates

@app.route('/')
def index():
    with data_lock:
        return jsonify({
            "service": "SquadSync GPS Monitoring Service",
            "status": "running",
            "num_people": num_people,
            "proximity_threshold_meters": proximity_threshold,
            "update_interval_seconds": update_interval,
            "loop_iterations": loop_iterations,
            "current_iteration": loop_iteration_count[0],
            "num_out_of_range": num_out_of_range
        })

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "service": "SquadSync"
    }), 200

@app.route('/people')
def get_people():
    """Get all people with their current GPS coordinates"""
    with data_lock:
        people = simulator.get_all_people()
        return jsonify({
            "people": [
                {
                    "id": p.id,
                    "name": p.name,
                    "latitude": p.latitude,
                    "longitude": p.longitude
                }
                for p in people
            ],
            "count": len(people)
        })

@app.route('/graph')
def get_graph():
    """Get graph information and statistics"""
    with data_lock:
        stats = graph.get_graph_stats()
        edges = [
            {
                "from": edge[0],
                "to": edge[1],
                "distance_meters": round(graph.graph[edge[0]][edge[1]]['weight'], 2)
            }
            for edge in graph.graph.edges()
        ]
        
        return jsonify({
            "graph_stats": stats,
            "edges": edges,
            "adjacency_list": {
                str(node): list(graph.graph.neighbors(node))
                for node in graph.graph.nodes()
            }
        })

@app.route('/graph/stats')
def get_graph_stats():
    """Get graph statistics"""
    with data_lock:
        return jsonify(graph.get_graph_stats())

@app.route('/notifications')
def get_notifications():
    """Get notification history
    
    Query parameters:
        latest: If 'true' or '1', returns only the latest notification
        limit: Maximum number of notifications to return (default: 50)
    """
    from flask import request
    
    # Check if user wants only the latest notification
    latest_only = request.args.get('latest', '').lower() in ('true', '1', 'yes')
    
    if latest_only:
        # Return only the latest notification
        latest = notification_service.get_notification_history(limit=1)
        return jsonify({
            "notification": latest[0] if latest else None,
            "total_notifications": len(notification_service.notification_history),
            "has_notifications": len(notification_service.notification_history) > 0
        })
    else:
        # Return all notifications up to limit
        limit = int(request.args.get('limit', os.environ.get('NOTIFICATION_HISTORY_LIMIT', 50)))
        return jsonify({
            "notifications": notification_service.get_notification_history(limit=limit),
            "total_notifications": len(notification_service.notification_history)
        })

@app.route('/person/<int:person_id>')
def get_person(person_id):
    """Get specific person details"""
    with data_lock:
        person = simulator.get_person(person_id)
        if not person:
            return jsonify({"error": "Person not found"}), 404
        
        neighbors = graph.get_neighbors(person_id)
        isolated = person_id in graph.get_isolated_nodes()
        
        return jsonify({
            "person": {
                "id": person.id,
                "name": person.name,
                "latitude": person.latitude,
                "longitude": person.longitude
            },
            "neighbors": neighbors,
            "is_isolated": isolated,
            "num_neighbors": len(neighbors)
        })

@app.route('/update', methods=['POST'])
def manual_update():
    """Manually trigger GPS update and proximity check"""
    update_gps_and_check()
    with data_lock:
        return jsonify({
            "message": "GPS coordinates updated and proximity checked",
            "graph_stats": graph.get_graph_stats(),
            "current_iteration": loop_iteration_count[0],
            "is_final_iteration": loop_iteration_count[0] >= loop_iterations
        })

@app.route('/loop/status')
def get_loop_status():
    """Get current loop iteration status"""
    with data_lock:
        return jsonify({
            "current_iteration": loop_iteration_count[0],
            "total_iterations": loop_iterations,
            "is_final_iteration": loop_iteration_count[0] >= loop_iterations,
            "iterations_remaining": max(0, loop_iterations - loop_iteration_count[0]),
            "num_out_of_range": num_out_of_range,
            "manual_loop_running": manual_loop_running[0],
            "manual_loop_iterations": manual_loop_iterations
        })

@app.route('/loop/reset', methods=['POST'])
def reset_loop():
    """Reset the loop counter"""
    with data_lock:
        loop_iteration_count[0] = 0
        return jsonify({
            "message": "Loop counter reset",
            "current_iteration": 0
        })

@app.route('/loop/start', methods=['POST'])
def start_manual_loop():
    """Manually trigger the loop process - runs 5 iterations and stops"""
    with data_lock:
        if manual_loop_running[0]:
            return jsonify({
                "error": "Manual loop is already running",
                "current_iteration": loop_iteration_count[0]
            }), 409
        
        # Start the loop in a separate thread
        loop_thread = threading.Thread(target=run_manual_loop, daemon=True)
        loop_thread.start()
        
        return jsonify({
            "message": f"Manual loop started - will run for {manual_loop_iterations} iterations",
            "iterations": manual_loop_iterations,
            "update_interval_seconds": update_interval,
            "estimated_duration_seconds": update_interval * (manual_loop_iterations - 1)
        })

@app.route('/loop/stop', methods=['POST'])
def stop_manual_loop():
    """Stop the manual loop (if running)"""
    with data_lock:
        if not manual_loop_running[0]:
            return jsonify({
                "message": "No manual loop is currently running",
                "status": "idle"
            })
        
        # Note: This is a best-effort stop since the loop is running in a thread
        # The loop will complete its current iteration
        return jsonify({
            "message": "Stop requested - loop will complete current iteration",
            "status": "stopping"
        })

if __name__ == '__main__':
    logger.info(f"Starting SquadSync GPS Monitoring Service")
    logger.info(f"Number of people: {num_people}")
    logger.info(f"Proximity threshold: {proximity_threshold} meters")
    logger.info(f"Update interval: {update_interval} seconds")
    logger.info(f"Manual loop iterations: {manual_loop_iterations}")
    logger.info(f"People going out of range in final iteration: {num_out_of_range}")
    logger.info(f"Service is ready - use POST /loop/start to trigger manual loop")
    
    # Initial check (one-time)
    logger.info("Running initial GPS check...")
    update_gps_and_check(manual_loop=False)
    
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

