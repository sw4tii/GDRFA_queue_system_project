# frontend_routes.py

from flask import Blueprint, render_template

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
