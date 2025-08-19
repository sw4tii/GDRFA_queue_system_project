from flask import Flask, render_template
from models.queue_manager import QueueManager
from routes.checkin import create_checkin_bp
from routes.queue import create_queue_bp
from routes.serve import create_serve_bp

# Initialize Flask app
app = Flask(__name__)

# Initialize Queue Manager (with SQLite database)
queue_manager = QueueManager("queue.db")

# Register backend blueprints
app.register_blueprint(create_checkin_bp(queue_manager))
app.register_blueprint(create_queue_bp(queue_manager))
app.register_blueprint(create_serve_bp(queue_manager))

# Frontend routes (just render templates)
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/checkin")
def checkin_page():
    return render_template("checkin.html")

@app.route("/queue")
def queue_page():
    return render_template("queue.html")

if __name__ == "__main__":
    app.run(debug=True)
