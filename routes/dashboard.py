from flask import Blueprint, jsonify

def create_dashboard_bp(queue_manager):
    dashboard_bp = Blueprint('dashboard', __name__)

    # 1. View full queue for a center
    @dashboard_bp.route('/<center>/queue', methods=['GET'])
    def get_center_queue(center):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center {center}"}), 400
        
        queue = queue_manager.get_queues(center)
        return jsonify({
            "center": center,
            "total_customers": len(queue),
            "queue": queue
        }), 200

    # 2. View current customer being served at a counter
    @dashboard_bp.route('/<center>/counter/<counter_name>/current', methods=['GET'])
    def get_current_customer(center, counter_name):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center {center}"}), 400
        
        current_customer = queue_manager.check_current_customer(counter_name, center)
        if not current_customer:
            return jsonify({"message": f"No customer is currently being served at {counter_name}"}), 200
        
        return jsonify({
            "counter": counter_name,
            "customer": current_customer
        }), 200

    # 3. Serve a customer and call next one for a counter
    @dashboard_bp.route('/<center>/counter/<counter_name>/serve/<int:ticket>', methods=['PATCH'])
    def serve_and_call_next(center, counter_name, ticket):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center {center}"}), 400

        # Mark current as served
        queue_manager.mark_customer_as_served(ticket, center)

        # Call next
        next_customer = queue_manager.call_next_customer(counter_name, center)
        if not next_customer:
            return jsonify({
                "message": f"Customer {ticket} served. No more waiting customers at {counter_name}."
            }), 200

        return jsonify({
            "message": f"Customer {ticket} served. "
                       f"Next: {next_customer['name']} (ticket {next_customer['ticket_number']}) "
                       f"called to {counter_name}.",
            "next_customer": next_customer
        }), 200

    return dashboard_bp
