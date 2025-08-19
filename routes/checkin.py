from flask import Blueprint, render_template, request
from models.queue_manager import QueueManager

def create_checkin_bp(queue_manager: QueueManager):
    checkin_bp = Blueprint("checkin", __name__)

    @checkin_bp.route("/checkin", methods=["GET", "POST"])
    def checkin():
        if request.method == "POST":
            name = request.form.get("name")
            age = request.form.get("age")
            service = request.form.get("service")
            health_issues = bool(request.form.get("health_issues"))
            center = request.form.get("center")

            ticket_number = queue_manager.add_person(name, age, service, health_issues, center)

            return render_template(
                "checkin.html",
                ticket_number=ticket_number,
                name=name,
                center=center
            )

        return render_template("checkin.html")

    return checkin_bp
