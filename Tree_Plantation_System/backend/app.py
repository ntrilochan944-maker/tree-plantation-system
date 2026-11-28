"""
Flask Application Factory & Entry Point
Tree Plantation and Monitoring System
"""

import os
from pathlib import Path
from flask import Flask, render_template, redirect, url_for, session
from dotenv import load_dotenv

# Define root paths
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent
FRONTEND_DIR = PROJECT_DIR / 'frontend'
TEMPLATES_DIR = FRONTEND_DIR / 'templates'
STATIC_DIR = FRONTEND_DIR / 'static'

# Load environment variables
load_dotenv(PROJECT_DIR / '.env')


def create_app():
    app = Flask(
        __name__,
        template_folder=str(TEMPLATES_DIR),
        static_folder=str(STATIC_DIR)
    )

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'forest-green-tree-plantation-secret-key-2026')
    app.config['TEMPLATES_AUTO_RELOAD'] = True

    # Register blueprints
    from backend.auth import auth_bp
    from backend.routes import main_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)

    # Friendly root-level redirects for login/logout
    @app.route('/login')
    def login_redirect():
        return redirect(url_for('auth.login'))

    @app.route('/logout')
    def logout_redirect():
        return redirect(url_for('auth.logout'))

    # Global template context processor
    @app.context_processor
    def inject_global_vars():
        return {
            'app_name': 'Tree Plantation & Monitoring System',
            'current_year': 2026,
            'current_user': {
                'id': session.get('admin_id'),
                'username': session.get('admin_username'),
                'name': session.get('admin_name', 'Admin'),
                'email': session.get('admin_email'),
                'role': session.get('admin_role', 'Administrator')
            } if 'admin_id' in session else None
        }

    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('login.html', error_message="404 - The requested page does not exist."), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('login.html', error_message=f"500 - Server encountered an error: {str(e)}"), 500

    return app


app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() in ('true', '1', 't')
    print(f"🌲 Starting Tree Plantation and Monitoring System on http://127.0.0.1:{port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
