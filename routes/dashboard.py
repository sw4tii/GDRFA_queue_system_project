from flask import Blueprint, jsonify, request
from datetime import datetime

def create_dashboard_bp(queue_manager):
    dashboard_bp = Blueprint('dashboard', __name__)

    @dashboard_bp.route('/api/<center>/queue', methods=['GET'])
    def get_center_queue(center):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center {center}"}), 400
        
        queue = queue_manager.get_queues(center)
        return jsonify({
            "center": center,
            "total_customers": len(queue),
            "queue": queue
            }), 200
    
    return dashboard_bp