# frontend_routes.py

from flask import Blueprint, render_template
from models.queue_manager import QueueManager
queue_manager = QueueManager()

frontend_bp = Blueprint('frontend', __name__)

@frontend_bp.route('/')
def home():
    return render_template("index.html")

@frontend_bp.route('/checkin')
def checkin_page():
    return render_template("checkin.html")

@frontend_bp.route('/queue')
def queue_page():
    return render_template("queue.html")

@frontend_bp.route('/api/<center>/serve/<int:ticket_number>', methods=["PATCH"])
def serve(center, ticket_number):
    # Call the serve_person method from the QueueManager class
    queue_manager.serve_person(center, ticket_number)
    return jsonify({"message": "Person served successfully"})

