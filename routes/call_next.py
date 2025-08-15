from flask import Blueprint, jsonify

def create_call_next_bp(queue_manager):
    """
    Function: create_call_next_bp
    Purpose: Create Blueprint for counter operations to call next customer
    Params:
      - queue_manager: QueueManager instance for queue operations
    Returns: Configured Blueprint instance
    """
    call_next_bp = Blueprint('call_next_bp', __name__)  # Create blueprint for counter operations

    @call_next_bp.route('/<center>/call_next/<counter_name>', methods=['PATCH'])
    def call_next(center, counter_name):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center: {center}"}), 400
        
        # Check if the counter has a current customer
        current_customer = queue_manager.check_current_customer(counter_name, center)

        if current_customer:
            return jsonify({
                "message": f"Counter {counter_name} is already serving customer {current_customer['name']} with ticket {current_customer['ticket_number']}",
                "status": current_customer['status']
            }), 200
        
        customer = queue_manager.call_next_customer(counter_name, center)

        
        if not customer:
            return jsonify({"message": "No waiting customers"}), 200
        
        if "error" in customer:
            return jsonify(customer), 200
        
        return jsonify({
            "message": f"Customer {customer['name']} with ticket {customer['ticket_number']} called to counter {counter_name}"
        }), 200
    
    return call_next_bp
