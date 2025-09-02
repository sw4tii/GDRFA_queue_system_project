from flask import Blueprint, request, redirect, url_for, flash
from flask_babel import gettext as _

def create_serve_bp(queue_manager):
    """
    Factory function for the serve blueprint.
    """
    serve_bp = Blueprint('serve', __name__)

    @serve_bp.route('/serve', methods=['POST'])
    
    def serve():
        """
        This route handles the 'Serve' button submission from the queue page.
        It marks the person as 'served' and removes them from the waiting queue.
        """
        ticket_number = request.form.get('ticket_number')
        center = request.form.get('center')

        
        if ticket_number and center:
            try:
                ticket_num_int = int(ticket_number)
                # This calls the method in QueueManager to serve a waiting customer.
                success = queue_manager.serve_from_queue(center, ticket_num_int)
                formatted_ticket = f"A-{ticket_num_int:03d}"
                if success:
                   flash(_("Ticket %(ticket)s was served successfully.", ticket=formatted_ticket), "success")
                else:
                    flash(_("Could not serve ticket %(ticket)s. It may have already been served or does not exist.", ticket=formatted_ticket), "warning")
            except Exception as e:
                print(f"Error serving ticket {ticket_number}: {e}")
                flash(_("An error occurred while trying to serve the ticket."), "error")

        # Redirect back to the queue page for the same center to see the update.
        return redirect(url_for('queue.queue', center=center))

    return serve_bp

