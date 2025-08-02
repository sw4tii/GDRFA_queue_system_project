from flask import Flask
from models.queue_manager import QueueManager
from db.database import init_db

from routes.checkin import create_checkin_bp
from routes.queue import create_queue_bp
from routes.serve import create_serve_bp

init_db("queue.db")

app = Flask(__name__)
queue_manager = QueueManager("queue.db")

# Register blueprints
app.register_blueprint(create_checkin_bp(queue_manager))
app.register_blueprint(create_queue_bp(queue_manager))
app.register_blueprint(create_serve_bp(queue_manager))


if __name__ == '__main__':
    app.run(debug=True)