from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from flask_babel import Babel, gettext as _
from models.queue_manager import QueueManager
from routes.checkin import create_checkin_bp
from routes.queue import create_queue_bp
from routes.status import create_status_bp
from routes.serve import create_serve_bp

# Initialize Flask app
app = Flask(__name__)
# A secret key is required for flash messages and session to work
app.secret_key = 'a_secure_random_secret_key'

# --- Babel (i18n) Configuration ---
LANGUAGES = ['en', 'ar']
app.config['BABEL_TRANSLATION_DIRECTORIES'] = 'translations'

def get_locale():
    """Determines which language to use for the request."""
    # 1. Get language from session if set
    if 'language' in session and session['language'] in LANGUAGES:
        return session['language']
    # 2. Otherwise, try to guess the language from the user's browser
    return request.accept_languages.best_match(LANGUAGES)

babel = Babel(app, locale_selector=get_locale)

# --- End Babel Configuration ---

# Initialize Queue Manager (with SQLite database)
queue_manager = QueueManager("queue.db")

# Register backend blueprints
app.register_blueprint(create_checkin_bp(queue_manager))
app.register_blueprint(create_queue_bp(queue_manager))
app.register_blueprint(create_serve_bp(queue_manager))
app.register_blueprint(create_status_bp(queue_manager))

# --- Frontend Routes ---

@app.before_request
def before_request():
    """Set the language for the current request."""
    g.language = get_locale()

@app.route('/language/<language>')
def set_language(language=None):
    """Sets the user's language in the session."""
    if language in LANGUAGES:
        session['language'] = language
    # Redirect to the previous page or home
    return redirect(request.referrer or url_for('home'))

# The root page
@app.route("/")
def home():
    centers = {
        center: _(center.replace('_', ' ').title())
        for center in queue_manager.VALID_CENTERS
    }
    return render_template("index.html", centers=centers)

if __name__ == "__main__":
    app.run(debug=True)
