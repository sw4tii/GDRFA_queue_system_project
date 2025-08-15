from flask import Blueprint, jsonify

def create_serve_bp(queue_manager):
    """
    Function: create_serve_bp
    Purpose: Create Blueprint for customer serving completion endpoints
    Params:
      - queue_manager: QueueManager instance for queue operations
    Returns: Configured Blueprint instance
    """
    serve_bp = Blueprint('serve_bp', __name__)  # Create blueprint for serving completion

    @serve_bp.route('/<center>/serve/<int:ticket>/<counter_name>', methods=['PATCH'])
    def serve_and_call_next(center, ticket, counter_name):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center: {center}"}), 400

        # 1️⃣ Mark the current customer as served
        queue_manager.mark_customer_as_served(ticket, center)

        # 2️⃣ Call the next customer for the same counter
        next_customer = queue_manager.call_next_customer(counter_name, center)

        if not next_customer:
            return jsonify({
                "message": f"Customer with ticket {ticket} served. No more waiting customers."
            }), 200

        return jsonify({
            "message": f"Customer with ticket {ticket} served. Next: {next_customer['name']} "
                       f"with ticket {next_customer['ticket_number']} called to counter {counter_name}.",
            "next_customer": next_customer
        }), 200

    return serve_bp
