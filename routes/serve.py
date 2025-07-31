from flask import Blueprint, jsonify





def create_serve_bp(queue_manager):
    serve_bp = Blueprint('serve_bp', __name__)
    
    @serve_bp.route('/api/serve/<int:ticket>', methods=['PATCH'])
    def serve_customer(ticket):
        queue_manager.mark_customer_as_served(ticket)
        return jsonify({"message": f"Customer with ticket {ticket} served"}), 200