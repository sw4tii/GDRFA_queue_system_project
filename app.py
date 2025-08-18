from flask import Flask
from models.queue_manager import QueueManager
from db.database import init_db

# Import blueprints
from routes.checkin import create_checkin_bp
from routes.queue import create_queue_bp
from routes.serve import create_serve_bp
from routes.dashboard import create_dashboard_bp
from routes.call_next import create_call_next_bp
from routes.frontend_routes import frontend_bp  # Frontend pages

# Initialize the Flask application
app = Flask(__name__)

# Initialize the SQLite database
init_db("queue.db")

# Create a QueueManager instance with the DB
queue_manager = QueueManager("queue.db")

# Register API blueprints (with /api prefix)
app.register_blueprint(create_checkin_bp(queue_manager), url_prefix="/api")
app.register_blueprint(create_queue_bp(queue_manager), url_prefix="/api")
#app.register_blueprint(create_serve_bp(queue_manager), url_prefix="/api")
#app.register_blueprint(create_call_next_bp(queue_manager), url_prefix="/api")
app.register_blueprint(create_dashboard_bp(queue_manager), url_prefix="/api")

# Register frontend blueprint (no prefix needed)
app.register_blueprint(frontend_bp)

# Start the Flask development server
if __name__ == '__main__':
    app.run(debug=True)
