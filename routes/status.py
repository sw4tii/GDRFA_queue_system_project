from flask import Blueprint, render_template, abort, request, redirect, url_for, flash
from werkzeug.exceptions import NotFound
from flask_babel import gettext as _

def create_status_bp(queue_manager):
    """Factory for the status blueprint."""
    status_bp = Blueprint('status', __name__, url_prefix='/status')

    @status_bp.route('/lookup', methods=['GET'])
    def redirect_to_status():
        """Handles the form from the homepage to redirect to the correct status page."""
        ticket_number_str = request.args.get('ticket_number')
        center = request.args.get('center')

        if not ticket_number_str or not center:
            flash(_("Please provide both a ticket number and a center."), "warning")
            return redirect(url_for('home'))
        
        try:
            # Handle formats like "A-005", "A-5", or just "5"
            if ticket_number_str.strip().upper().startswith('A-'):
                ticket_number = int(ticket_number_str.strip()[2:])
            else:
                ticket_number = int(ticket_number_str.strip())
        except (ValueError, TypeError):
            flash(_("Invalid ticket number format: '%(ticket)s'. Please use a valid number or format like A-123.", ticket=ticket_number_str), "danger")
            return redirect(url_for('home'))

        # Check if customer exists before redirecting
        customer_details = queue_manager.get_customer_details(center, ticket_number)
        if not customer_details:
            flash(_("Ticket '%(ticket)s' not found for today at %(center_name)s.", ticket=ticket_number_str, center_name=center.replace('_', ' ').title()), "danger")
            return redirect(url_for('home'))

        return redirect(url_for('.queue_status', center=center, ticket_number=ticket_number))

    @status_bp.route('/<center>/<int:ticket_number>')
    def queue_status(center, ticket_number):
        """Displays the live status for a specific ticket."""
        if not queue_manager.is_valid_center(center):
            abort(404)

        try:
            # Get customer's service and other details
            customer_details = queue_manager.get_customer_details(center, ticket_number)
            if not customer_details:
                # This handles cases where the ticket number is invalid for the center/day
                raise NotFound

            # Get queue position and serving status
            position_or_status = queue_manager.get_customer_position(center, ticket_number)
            center_display_name = center.replace('_', ' ').title()

            # Handle position or status text for display
            if isinstance(position_or_status, int):
                position_display = position_or_status
            elif position_or_status == 'serving':
                position_display = _('Being served')
            elif position_or_status == 'served':
                position_display = _('Served')
            else: # 'not_found' or other statuses
                position_display = _('Status Unavailable')

            return render_template(
                'queue_status.html',
                center=center,
                center_display_name=center_display_name,
                ticket_number=ticket_number,
                position=position_display,
                service=customer_details.get('service', 'N/A'),
                name=customer_details.get('name', 'Valued Customer')
            )
        except NotFound:
            abort(404)
        except Exception as e:
            print(f"Error loading status page: {e}")
            flash(_("An unexpected error occurred while retrieving the queue status."), "danger")
            return redirect(url_for('home'))

    return status_bp
