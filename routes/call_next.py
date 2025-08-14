from flask import Blueprint, jsonify

def create_call_next_bp(queue_manager):
    call_next_bp = Blueprint('call_next_bp', __name__)

    @call_next_bp.route('/<center>/call_next/<counter_name>', methods=['PATCH'])
    def call_next(center, counter_name):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center: {center}"}), 400
        
        customer = queue_manager.call_next_customer(counter_name, center)
        if not customer:
            return jsonify({"message": "No waiting customers"}), 200
        
        return jsonify({
            "message": f"Customer {customer['name']} with ticket {customer['ticket_number']} called to counter {counter_name}"
        }), 200
    
    return call_next_bp
