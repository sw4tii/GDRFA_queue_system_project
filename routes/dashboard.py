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
    
    @dashboard_bp.route('/api/<center>/next', methods=['POST'])
    def call_next_customer(center):
        # Validate center name
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center {center}"}), 400
        
        # Get the queue for this center
        queue = queue_manager.get_queues(center)
        if not queue:
            return jsonify({"message": "No customers in queue"}), 200
        
        # Get the first customer in line (FIFO)
        next_customer = queue[0]

        # Mark this customer as served
        queue_manager.mark_customer_served(next_customer["id"], center)

        return jsonify({
            "message": "Next customer called",
            "customer": next_customer
        }), 200

        
        
    return dashboard_bp
