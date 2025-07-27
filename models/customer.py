from datetime import datetime


class Customer:
    def __init__(self, name, age, service, health_issues=False, checkin_time=None, ticket=None):
        self.ticket = ticket
        self.name = name
        self.age = age
        self.service = service
        self.health_issues = health_issues
        self.checkin_time = datetime.now()

    def to_dict(self):
        return {
            "ticket": self.ticket,
            "name": self.name,
            "age": self.age,
            "service": self.service,
            "health_issues": self.health_issues,
            "checkin_time": self.checkin_time.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def assign_priority(self):
        if self.health_issues.lower() == 'high risk':
            return 1
        elif self.age >= 60:
            return 2
        else:
            return 3