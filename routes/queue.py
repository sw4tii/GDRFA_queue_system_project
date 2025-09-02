from flask import Blueprint, render_template, request, flash, redirect, url_for
from models.queue_manager import QueueManager
from flask_babel import gettext as _

def create_queue_bp(queue_manager: QueueManager):
    queue_bp = Blueprint("queue", __name__)

    @queue_bp.route("/queue", methods=["GET"])
    def queue():
        # A more robust solution would be to get this list from a database
        # or a configuration file. We'll get it from the queue manager.
        centers = queue_manager.VALID_CENTERS
        
        current_center = request.args.get("center", centers[0])

        if current_center not in centers:
            flash(_("Center '%(center)s' does not exist. Showing queue for %(fallback)s.", center=current_center, fallback=centers[0]), "warning")
            return redirect(url_for('queue.queue', center=centers[0]))

        queue_data = queue_manager.get_queues(current_center)
        return render_template(
            "queue.html", 
            queue=queue_data, 
            current_center=current_center, 
            centers=centers
        )

    return queue_bp
