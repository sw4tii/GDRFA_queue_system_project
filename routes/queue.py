from flask import Blueprint, jsonify





def create_queue_bp(queue_manager):
    queue_bp = Blueprint('queue_bp', __name__)

    @queue_bp.route('/api/queue', methods=['GET'])
    def get_queue():
        return jsonify({"queue": queue_manager.get_queues()})
    
    return queue_bp