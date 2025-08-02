from flask import Blueprint, jsonify





def create_serve_bp(queue_manager):
    serve_bp = Blueprint('serve_bp', __name__)
    
    @serve_bp.route('/api/<center>/serve/<int:ticket>', methods=['PATCH'])
    def serve_customer(center, ticket):

        if not queue_manager.is_valid_center(center):
            return jsonify({"error": f"Invalid center: {center}"}), 400
        
        queue_manager.mark_customer_as_served(ticket, center)
        return jsonify({"message": f"Customer with ticket {ticket} served"}), 200
    
    return serve_bp