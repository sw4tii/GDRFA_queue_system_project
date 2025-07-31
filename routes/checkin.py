from flask import Blueprint, request, jsonify





def create_checkin_bp(queue_manager):
    checkin_bp = Blueprint('checkin_bp', __name__)

    @checkin_bp.route('/api/checkin', methods=['POST'])
    def add_customer():
        data = request.json
        name = data.get("name")
        age = data.get("age")
        service = data.get("service")
        health_issues = data.get("health_issues", False)

        if not all ([name, age, service]):
            return jsonify({"Error: Missing required fields"}), 400
        
        ticket_number = queue_manager.add_customer(name, age, service, health_issues)

        return jsonify({
            "message": "Customer added successfully",
            "ticket_number": ticket_number
        }), 201
    
    return checkin_bp