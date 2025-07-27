from flask import Flask, request, jsonify
from models.queue_manager import QueueManager
from db.database import init_db

init_db()

app = Flask(__name__)
queue_manager = QueueManager()

@app.route('/api/add_customer', methods=['POST'])
def add_customer():
    data = request.get_json()
    name = data.get('name')
    age = data.get('age')
    service = data.get('service')
    health_issues = data.get('health_issues', False)

    if not name or age is None or not service:
        return jsonify({'error': 'Name, age, and service are required'}), 400

    
    ticket, customer = queue_manager.add_customer(name, age, service, health_issues)
    return jsonify({'message': 'Customer added to queue', 
                    'ticket': ticket, 
                    'customer': customer.to_dict()}), 201

@app.route('/api/queue', methods=['GET'])
def get_queue():
    return jsonify({"queue": queue_manager.get_queues()})

if __name__ == '__main__':
    app.run(debug=True)