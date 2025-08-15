from flask import Blueprint, jsonify

def create_queue_bp(queue_manager):
    """
    Function: create_queue_bp
    Purpose: Create Blueprint for queue status monitoring endpoints
    Params:
      - queue_manager: QueueManager instance for queue operations
    Returns: Configured Blueprint instance
    """
    queue_bp = Blueprint('queue_bp', __name__)  # Create blueprint for queue visibility

    @queue_bp.route('/api/<center>/queue', methods=['GET'])
    def get_queue(center):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center: {center}"}), 400

        return jsonify({"queue": queue_manager.get_queues()})
    
    return queue_bp
