from models.customer import Customer

class QueueManager:
    def __init__(self):
        self.customers = []
        self.counter = 1

    def add_customer(self, name, age, service, health_issues=False):
        customer = Customer(name, age, service, health_issues)
        ticket_number = self.counter
        self.counter += 1
        self.customers.append((ticket_number, customer))
        return ticket_number, customer

    def get_queues(self):
        return [
            {"ticket": t, **cust.to_dict()} for t, cust in self.customers
        ]