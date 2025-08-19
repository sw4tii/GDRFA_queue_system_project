from flask import Blueprint, render_template, request
from models.queue_manager import QueueManager

def create_queue_bp(queue_manager: QueueManager):
    queue_bp = Blueprint("queue", __name__)

    @queue_bp.route("/queue", methods=["GET"])
    def queue():
        center = request.args.get("center", "center1")
        queue_data = queue_manager.get_queues(center)
        return render_template("queue.html", queue=queue_data, center=center)

    return queue_bp
