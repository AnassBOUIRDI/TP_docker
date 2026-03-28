from flask import Flask
from app.database import init_db
from app.routes import bp

def create_app():
    """Factory function pour créer l'application Flask."""
    app = Flask(__name__)
    app.secret_key = 'dev-secret-key-change-in-production'
    
    # Initialiser la base de données
    init_db()
    
    # Enregistrer les blueprints
    app.register_blueprint(bp)
    
    return app

