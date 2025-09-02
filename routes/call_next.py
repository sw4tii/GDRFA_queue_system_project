from flask import Blueprint, jsonify
from flask_babel import gettext as _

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
            return jsonify({"error": _("Invalid center: %(center)s", center=center)}), 400
        
        # Check if the counter has a current customer
        current_customer = queue_manager.check_current_customer(counter_name, center)

        if current_customer:
            formatted_ticket = f"A-{current_customer['ticket_number']:03d}"
            current_customer['ticket_number'] = formatted_ticket
            return jsonify({
                "message": _("Counter %(counter)s is already serving customer %(name)s with ticket %(ticket)s",
                           counter=counter_name, name=current_customer['name'], ticket=formatted_ticket),
                "status": current_customer['status'],
                "customer": current_customer
            }), 200
        
        customer = queue_manager.call_next_customer(counter_name, center)
        

        if not customer:
            return jsonify({"message": _("No waiting customers")}), 200
        
        if "error" in customer:
            return jsonify(customer), 200
        
        formatted_ticket = f"A-{customer['ticket_number']:03d}"
        customer['ticket_number'] = formatted_ticket
        
        return jsonify({
            "message": _("Customer %(name)s with ticket %(ticket)s called to counter %(counter)s",
                       name=customer['name'], ticket=formatted_ticket, counter=counter_name),
            "customer": customer
        }), 200
    
    return call_next_bp
