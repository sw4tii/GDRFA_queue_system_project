from flask import Blueprint, jsonify
from flask_babel import gettext as _

def create_dashboard_bp(queue_manager):
    dashboard_bp = Blueprint('dashboard', __name__)

    # 1. View full queue for a center
    @dashboard_bp.route('/<center>/queue', methods=['GET'])
    def get_center_queue(center):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": _("Invalid center %(center)s", center=center)}), 400
        
        queue = queue_manager.get_queues(center)
        for customer in queue:
            customer['ticket_number'] = f"A-{customer['ticket_number']:03d}"
        return jsonify({
            "center": center,
            "total_customers": len(queue),
            "queue": queue
        }), 200

    # 2. View current customer being served at a counter
    @dashboard_bp.route('/<center>/counter/<counter_name>/current', methods=['GET'])
    def get_current_customer(center, counter_name):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": _("Invalid center %(center)s", center=center)}), 400
        
        current_customer = queue_manager.check_current_customer(counter_name, center)
        if not current_customer:
            return jsonify({"message": _("No customer is currently being served at %(counter_name)s", counter_name=counter_name)}), 200
        
        current_customer['ticket_number'] = f"A-{current_customer['ticket_number']:03d}"
        return jsonify({
            "counter": counter_name,
            "customer": current_customer
        }), 200

    # 3. Serve a customer and call next one for a counter
    @dashboard_bp.route('/<center>/counter/<counter_name>/serve/<string:ticket_str>', methods=['PATCH'])
    def serve_and_call_next(center, counter_name, ticket_str):
        if not queue_manager.is_valid_center(center):
            return jsonify({"error": _("Invalid center %(center)s", center=center)}), 400
        
        try:
            if ticket_str.strip().upper().startswith('A-'):
                ticket = int(ticket_str.strip()[2:])
            else:
                ticket = int(ticket_str.strip())
        except (ValueError, TypeError):
            return jsonify({"error": _("Invalid ticket number format: '%(ticket_str)s'", ticket_str=ticket_str)}), 400

        # Mark current as served
        queue_manager.mark_customer_as_served(ticket, center)

        # Call next
        next_customer = queue_manager.call_next_customer(counter_name, center)
        formatted_served_ticket = f"A-{ticket:03d}"

        if not next_customer:
            return jsonify({
                "message": _("Customer %(ticket)s served. No more waiting customers at %(counter)s.", ticket=formatted_served_ticket, counter=counter_name)
            }), 200

        formatted_next_ticket = f"A-{next_customer['ticket_number']:03d}"
        next_customer['ticket_number'] = formatted_next_ticket
        return jsonify({
            "message": _("Customer %(served_ticket)s served. Next: %(next_name)s (ticket %(next_ticket)s) called to %(counter)s.",
                       served_ticket=formatted_served_ticket, next_name=next_customer['name'],
                       next_ticket=formatted_next_ticket, counter=counter_name),
            "next_customer": next_customer
        }), 200

    return dashboard_bp

