from flask import Blueprint, render_template, request, jsonify
from models.queue_manager import QueueManager
from flask_babel import gettext as _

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

            # Basic validation
            if not all([name, age, service, center]):
                return render_template(
                    "checkin.html", 
                    error=_("All fields are required."),
                    services=queue_manager.get_all_services()
                )

            if center not in queue_manager.get_centers_for_service(service):
                return render_template(
                    "checkin.html", 
                    error=_("Invalid center for the selected service."), 
                    services=queue_manager.get_all_services()
                )

            ticket_number = queue_manager.add_person(name, age, service, health_issues, center)

            return render_template(
                "checkin_success.html",
                ticket_number=ticket_number,
                name=name,
                center=center
            )

        # GET request logic
        services = queue_manager.get_all_services()
        prefill_data = {
            "name": request.args.get("name"),
            "age": request.args.get("age"),
            "service": request.args.get("service"),
            "center": request.args.get("center"),
        }
        return render_template("checkin.html", services=services, prefill=prefill_data)

    @checkin_bp.route("/api/centers")
    def get_centers():
        service = request.args.get("service")
        if not service:
            return jsonify({"error": _("Service parameter is required")}), 400
        
        centers = queue_manager.get_centers_for_service(service)
        # Format for easy consumption by frontend JS
        formatted_centers = {c: _(c.replace("_", " ").title()) for c in centers}
        return jsonify(formatted_centers)

    return checkin_bp