"""
Authentication Module
Tree Plantation and Monitoring System
Handles admin login, logout, session persistence, and route protection.
"""

from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from backend.database import query_db

auth_bp = Blueprint('auth', __name__)


def login_required(f):
    """
    Decorator to ensure user is logged in as an administrator.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please log in with your administrative credentials to continue.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Admin login route.
    """
    if 'admin_id' in session:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            flash('Please provide both username and password.', 'danger')
            return render_template('login.html', username=username)

        try:
            admin = query_db(
                "SELECT * FROM admins WHERE username = %s LIMIT 1",
                (username,),
                one=True
            )

            if admin and check_password_hash(admin['password_hash'], password):
                session.clear()
                session['admin_id'] = admin['id']
                session['admin_username'] = admin['username']
                session['admin_name'] = admin['full_name']
                session['admin_email'] = admin['email']
                session['admin_role'] = admin['role']

                flash(f"Welcome back, {admin['full_name']}!", 'success')
                next_url = request.args.get('next')
                if next_url and next_url.startswith('/'):
                    return redirect(next_url)
                return redirect(url_for('main.dashboard'))
            else:
                flash('Invalid administrative username or password. Please try again.', 'danger')
        except Exception as e:
            flash(f'Database error during login: {str(e)}', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    """
    Admin logout route.
    """
    session.clear()
    flash('You have been logged out securely.', 'info')
    return redirect(url_for('auth.login'))
