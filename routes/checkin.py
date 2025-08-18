from flask import Blueprint, request, jsonify

def create_checkin_bp(queue_manager):
    """
    Function: create_checkin_bp
    Purpose: Create Blueprint for customer checkin API endpoints
    Params:
      - queue_manager: QueueManager instance for queue operations
    Returns: Configured Blueprint instance
    """
    checkin_bp = Blueprint('checkin_bp', __name__)  # Create blueprint for checkin routes

    @checkin_bp.route('/<center>/checkin', methods=['POST'])
    def checkin(center):
        # Validate center
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center: {center}"}), 400

        # Get JSON data
        data = request.json
        name = data.get("name")
        age = data.get("age")
        service = data.get("service")
        health_issues = data.get("health_issues", False)

        # Validate required fields
        if not all([name, age, service]):
            return jsonify({"error": "Missing required fields"}), 400

        # Add customer to center queue
        ticket_number = queue_manager.add_customer(name, age, service, health_issues, center)

        return jsonify({
            "message": "Customer added successfully",
            "ticket_number": ticket_number,
            "center": center
        }), 201

    return checkin_bp
