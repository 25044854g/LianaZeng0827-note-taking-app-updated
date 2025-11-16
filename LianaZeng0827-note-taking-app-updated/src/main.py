import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from src.models.user import db
from src.routes.user import user_bp
from src.routes.note import note_bp
from src.routes.translate import translate_bp
from src.routes.generate import generate_bp
from src.models.note import Note

# Determine a writable instance path
if os.name == 'nt':
    default_instance_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance')
else:
    default_instance_path = '/tmp'

instance_path = os.getenv('INSTANCE_PATH', default_instance_path)
os.makedirs(instance_path, exist_ok=True)

# Initialize Flask app with explicit instance_path to avoid read-only locations
app = Flask(
    __name__,
    static_folder=os.path.join(os.path.dirname(__file__), 'static'),
    instance_path=instance_path,
)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-secret-key')
default_sqlite_path = os.path.join(instance_path, 'app.db')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', f"sqlite:///{default_sqlite_path}")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Enable CORS for all routes
CORS(app)

# register blueprints
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(note_bp, url_prefix='/api')
app.register_blueprint(translate_bp, url_prefix='/api')
app.register_blueprint(generate_bp)
# Initialize database
db.init_app(app)

# Health check endpoint
@app.route('/api/health')
def health_check():
    return jsonify({"status": "healthy", "version": "1.0.0"})

# Static file serving
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
        return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404

# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    app.run(host='localhost', port=3000, debug=True)
