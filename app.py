from flask import Flask, request, jsonify
from models.queue_manager import QueueManager
from db.database import init_db

init_db()

app = Flask(__name__)
queue_manager = QueueManager()

@app.route('/api/checkin', methods=['POST'])
def add_customer():
    data = request.json
    name = data.get("name")
    age = data.get("age")
    service = data.get("service")
    health_issues = data.get("health_issues", False)

    if not all([name, age, service]):
        return jsonify({"error": "Missing required fields"}), 400

    ticket_number = queue_manager.add_customer(name, age, service, health_issues)
    
    return jsonify({
        "message": "Customer added successfully",
        "ticket_number": ticket_number
    }), 201

@app.route('/api/queue', methods=['GET'])
def get_queue():
    return jsonify({"queue": queue_manager.get_queues()})

@app.route('/api/serve/<int:ticket>', methods=['PATCH'])
def serve_customer(ticket):
    queue_manager.mark_customer_served(ticket)
    return jsonify({"message": f"Customer with ticket {ticket} has been served."}), 200


if __name__ == '__main__':
    app.run(debug=True)