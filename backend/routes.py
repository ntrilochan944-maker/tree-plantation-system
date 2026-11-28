"""
Core Application Routes
Tree Plantation and Monitoring System
Implements Dashboard, Tree Registration, Plantation Events, Monitoring,
Maintenance, Location Management, Reports & Analytics, and Chart APIs.
Handles database exceptions gracefully with actionable user alerts.
"""

import csv
import io
import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, Response, session
from backend.database import query_db, modify_db
from backend.auth import login_required

main_bp = Blueprint('main', __name__)


# -------------------------------------------------------------
# Home & Dashboard
# -------------------------------------------------------------
@main_bp.route('/')
def index():
    if 'admin_id' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    try:
        # Aggregate statistics from actual database
        total_trees_res = query_db("SELECT COUNT(*) as cnt FROM trees", one=True)
        total_trees = total_trees_res['cnt'] if total_trees_res else 0

        healthy_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Healthy'", one=True)
        healthy_trees = healthy_res['cnt'] if healthy_res else 0

        attention_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Needs Attention'", one=True)
        attention_trees = attention_res['cnt'] if attention_res else 0

        critical_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Critical'", one=True)
        critical_trees = critical_res['cnt'] if critical_res else 0

        dead_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Dead'", one=True)
        dead_trees = dead_res['cnt'] if dead_res else 0

        locations_res = query_db("SELECT COUNT(*) as cnt FROM locations", one=True)
        total_locations = locations_res['cnt'] if locations_res else 0

        maintenance_res = query_db("SELECT COUNT(*) as cnt FROM maintenance_records", one=True)
        total_maintenance = maintenance_res['cnt'] if maintenance_res else 0

        events_res = query_db("SELECT COUNT(*) as cnt FROM plantation_events", one=True)
        total_events = events_res['cnt'] if events_res else 0

        if total_trees > 0:
            survival_rate = round(((total_trees - dead_trees) / total_trees) * 100, 1)
        else:
            survival_rate = 100.0

        recent_trees = query_db("""
            SELECT t.id, t.tree_code, t.name, t.species, t.plantation_date, t.health_status, l.name as location_name
            FROM trees t
            LEFT JOIN locations l ON t.location_id = l.id
            ORDER BY t.created_at DESC LIMIT 5
        """)

        recent_events = query_db("""
            SELECT e.id, e.event_name, e.event_date, e.trees_planted, e.organizer_name, l.name as location_name
            FROM plantation_events e
            LEFT JOIN locations l ON e.location_id = l.id
            ORDER BY e.event_date DESC LIMIT 5
        """)

        recent_monitoring = query_db("""
            SELECT m.id, m.inspection_date, m.height, m.health_status, m.inspector_name, t.tree_code, t.name as tree_name
            FROM monitoring_records m
            JOIN trees t ON m.tree_id = t.id
            ORDER BY m.inspection_date DESC LIMIT 5
        """)

        stats = {
            'total_trees': total_trees,
            'healthy_trees': healthy_trees,
            'attention_trees': attention_trees,
            'critical_trees': critical_trees,
            'dead_trees': dead_trees,
            'total_locations': total_locations,
            'survival_rate': survival_rate,
            'total_maintenance': total_maintenance,
            'total_events': total_events
        }

        return render_template(
            'dashboard.html',
            stats=stats,
            recent_trees=recent_trees,
            recent_events=recent_events,
            recent_monitoring=recent_monitoring
        )
    except Exception as e:
        flash(f"Database notice: {str(e)}. Please ensure MySQL is running and configured.", "danger")
        return render_template('dashboard.html', stats={}, recent_trees=[], recent_events=[], recent_monitoring=[])


# -------------------------------------------------------------
# Dynamic Chart API Endpoint
# -------------------------------------------------------------
@main_bp.route('/api/dashboard/charts')
@login_required
def dashboard_charts_api():
    """
    Returns real database aggregated data formatted specifically for Chart.js.
    """
    try:
        # 1. Monthly plantation statistics
        monthly_data = query_db("""
            SELECT DATE_FORMAT(plantation_date, '%Y-%m') as ym,
                   DATE_FORMAT(plantation_date, '%b %Y') as month_label,
                   COUNT(*) as tree_count
            FROM trees
            GROUP BY ym, month_label
            ORDER BY ym ASC
            LIMIT 12
        """)

        # 2. Health status distribution
        health_data = query_db("""
            SELECT health_status, COUNT(*) as count
            FROM trees
            GROUP BY health_status
        """)

        # 3. Tree growth progress (average initial vs current height by species)
        growth_data = query_db("""
            SELECT species,
                   ROUND(AVG(initial_height), 2) as avg_initial,
                   ROUND(AVG(current_height), 2) as avg_current
            FROM trees
            GROUP BY species
            ORDER BY avg_current DESC
            LIMIT 6
        """)

        # 4. Location-wise plantation statistics
        location_data = query_db("""
            SELECT l.name as location_name, COUNT(t.id) as tree_count
            FROM locations l
            LEFT JOIN trees t ON l.id = t.location_id
            GROUP BY l.id, l.name
            ORDER BY tree_count DESC
            LIMIT 8
        """)

        return jsonify({
            'success': True,
            'monthly': {
                'labels': [row['month_label'] for row in monthly_data],
                'data': [row['tree_count'] for row in monthly_data]
            },
            'health': {
                'labels': [row['health_status'] for row in health_data],
                'data': [row['count'] for row in health_data]
            },
            'growth': {
                'labels': [row['species'] for row in growth_data],
                'initial': [float(row['avg_initial']) for row in growth_data],
                'current': [float(row['avg_current']) for row in growth_data]
            },
            'locations': {
                'labels': [row['location_name'] for row in location_data],
                'data': [row['tree_count'] for row in location_data]
            }
        })
    except Exception as e:
        # Return fallback empty structure to prevent JS console errors if DB is unreachable
        return jsonify({
            'success': False,
            'error': str(e),
            'monthly': {'labels': [], 'data': []},
            'health': {'labels': [], 'data': []},
            'growth': {'labels': [], 'initial': [], 'current': []},
            'locations': {'labels': [], 'data': []}
        })


# -------------------------------------------------------------
# Tree Registration & Management
# -------------------------------------------------------------
@main_bp.route('/trees')
@login_required
def trees_list():
    try:
        search = request.args.get('search', '').strip()
        species_filter = request.args.get('species', '').strip()
        health_filter = request.args.get('health_status', '').strip()
        location_filter = request.args.get('location_id', '').strip()

        query = """
            SELECT t.*, l.name as location_name, l.city as location_city
            FROM trees t
            LEFT JOIN locations l ON t.location_id = l.id
            WHERE 1=1
        """
        params = []

        if search:
            query += " AND (t.tree_code LIKE %s OR t.name LIKE %s OR t.species LIKE %s)"
            wildcard = f"%{search}%"
            params.extend([wildcard, wildcard, wildcard])

        if species_filter:
            query += " AND t.species = %s"
            params.append(species_filter)

        if health_filter:
            query += " AND t.health_status = %s"
            params.append(health_filter)

        if location_filter:
            query += " AND t.location_id = %s"
            params.append(location_filter)

        query += " ORDER BY t.id DESC"

        trees = query_db(query, tuple(params))
        all_species = query_db("SELECT DISTINCT species FROM trees ORDER BY species ASC")
        all_locations = query_db("SELECT id, name FROM locations ORDER BY name ASC")

        return render_template(
            'trees.html',
            trees=trees,
            species_list=[s['species'] for s in all_species],
            locations_list=all_locations,
            current_search=search,
            current_species=species_filter,
            current_health=health_filter,
            current_location=location_filter
        )
    except Exception as e:
        flash(f"Error loading trees: {str(e)}", "danger")
        return render_template('trees.html', trees=[], species_list=[], locations_list=[])


@main_bp.route('/trees/add', methods=['GET', 'POST'])
@login_required
def add_tree():
    locations = []
    try:
        locations = query_db("SELECT id, name, city FROM locations ORDER BY name ASC")
    except Exception as e:
        flash(f"Database warning: {str(e)}", "warning")

    if request.method == 'POST':
        tree_code = request.form.get('tree_code', '').strip()
        name = request.form.get('name', '').strip()
        species = request.form.get('species', '').strip()
        plantation_date = request.form.get('plantation_date', '').strip()
        location_id = request.form.get('location_id', '').strip()
        latitude = request.form.get('latitude', '').strip()
        longitude = request.form.get('longitude', '').strip()
        initial_height = request.form.get('initial_height', '').strip()
        current_height = request.form.get('current_height', '').strip()
        health_status = request.form.get('health_status', 'Healthy').strip()
        watering_frequency = request.form.get('watering_frequency', 'Twice a week').strip()
        description = request.form.get('description', '').strip()

        # Validation
        if not name or not species or not plantation_date or not location_id or not initial_height:
            flash("Please fill in all required fields (Name, Species, Date, Location, Initial Height).", "danger")
            return render_template('add_tree.html', locations=locations, form_data=request.form, is_edit=False)

        # Generate unique tree_code if not provided
        if not tree_code:
            now = datetime.datetime.now()
            cnt = 1
            try:
                count_res = query_db("SELECT COUNT(*) as cnt FROM trees", one=True)
                if count_res:
                    cnt = count_res['cnt'] + 1
            except Exception:
                pass
            tree_code = f"TREE-{now.year}-{cnt:04d}"

        # Default current_height to initial_height if empty
        if not current_height:
            current_height = initial_height

        lat_val = float(latitude) if latitude else 0.0
        lng_val = float(longitude) if longitude else 0.0

        try:
            modify_db("""
                INSERT INTO trees (tree_code, name, species, plantation_date, location_id, latitude, longitude,
                                   initial_height, current_height, health_status, watering_frequency, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                tree_code, name, species, plantation_date, int(location_id),
                lat_val, lng_val, float(initial_height), float(current_height),
                health_status, watering_frequency, description
            ))
            flash(f"Tree '{name}' ({tree_code}) has been successfully registered!", "success")
            return redirect(url_for('main.trees_list'))
        except Exception as e:
            flash(f"Error registering tree: {str(e)}", "danger")
            return render_template('add_tree.html', locations=locations, form_data=request.form, is_edit=False)

    return render_template('add_tree.html', locations=locations, form_data={}, is_edit=False)


@main_bp.route('/trees/edit/<int:tree_id>', methods=['GET', 'POST'])
@login_required
def edit_tree(tree_id):
    tree = None
    locations = []
    try:
        tree = query_db("SELECT * FROM trees WHERE id = %s", (tree_id,), one=True)
        locations = query_db("SELECT id, name, city FROM locations ORDER BY name ASC")
    except Exception as e:
        flash(f"Database error: {str(e)}", "danger")

    if not tree:
        flash("The requested tree was not found.", "danger")
        return redirect(url_for('main.trees_list'))

    if request.method == 'POST':
        tree_code = request.form.get('tree_code', '').strip()
        name = request.form.get('name', '').strip()
        species = request.form.get('species', '').strip()
        plantation_date = request.form.get('plantation_date', '').strip()
        location_id = request.form.get('location_id', '').strip()
        latitude = request.form.get('latitude', '').strip()
        longitude = request.form.get('longitude', '').strip()
        initial_height = request.form.get('initial_height', '').strip()
        current_height = request.form.get('current_height', '').strip()
        health_status = request.form.get('health_status', 'Healthy').strip()
        watering_frequency = request.form.get('watering_frequency', 'Twice a week').strip()
        description = request.form.get('description', '').strip()

        if not name or not species or not plantation_date or not location_id:
            flash("Please fill in all required fields.", "danger")
            return render_template('add_tree.html', locations=locations, form_data=request.form, is_edit=True, tree_id=tree_id)

        lat_val = float(latitude) if latitude else 0.0
        lng_val = float(longitude) if longitude else 0.0

        try:
            modify_db("""
                UPDATE trees
                SET tree_code = %s, name = %s, species = %s, plantation_date = %s, location_id = %s,
                    latitude = %s, longitude = %s, initial_height = %s, current_height = %s,
                    health_status = %s, watering_frequency = %s, description = %s
                WHERE id = %s
            """, (
                tree_code, name, species, plantation_date, int(location_id),
                lat_val, lng_val, float(initial_height), float(current_height),
                health_status, watering_frequency, description, tree_id
            ))
            flash(f"Tree '{name}' details updated successfully!", "success")
            return redirect(url_for('main.trees_list'))
        except Exception as e:
            flash(f"Error updating tree: {str(e)}", "danger")

    return render_template('add_tree.html', locations=locations, form_data=tree, is_edit=True, tree_id=tree_id)


@main_bp.route('/trees/delete/<int:tree_id>', methods=['POST'])
@login_required
def delete_tree(tree_id):
    try:
        tree = query_db("SELECT name, tree_code FROM trees WHERE id = %s", (tree_id,), one=True)
        if tree:
            modify_db("DELETE FROM trees WHERE id = %s", (tree_id,))
            flash(f"Tree {tree['tree_code']} ({tree['name']}) has been deleted.", "info")
        else:
            flash("Tree not found.", "warning")
    except Exception as e:
        flash(f"Error deleting tree: {str(e)}", "danger")
    return redirect(url_for('main.trees_list'))


@main_bp.route('/trees/view/<int:tree_id>')
@login_required
def view_tree(tree_id):
    """
    Returns full tree details with monitoring & maintenance history in JSON for modal view or page view.
    """
    try:
        tree = query_db("""
            SELECT t.*, l.name as location_name, l.city as location_city, l.state as location_state
            FROM trees t
            LEFT JOIN locations l ON t.location_id = l.id
            WHERE t.id = %s
        """, (tree_id,), one=True)

        if not tree:
            return jsonify({'success': False, 'error': 'Tree not found'}), 404

        monitoring = query_db("""
            SELECT * FROM monitoring_records
            WHERE tree_id = %s
            ORDER BY inspection_date DESC
        """, (tree_id,))

        maintenance = query_db("""
            SELECT * FROM maintenance_records
            WHERE tree_id = %s
            ORDER BY maintenance_date DESC
        """, (tree_id,))

        # Format dates for JSON
        if tree.get('plantation_date'):
            tree['plantation_date'] = str(tree['plantation_date'])
        for m in monitoring:
            if m.get('inspection_date'):
                m['inspection_date'] = str(m['inspection_date'])
        for mt in maintenance:
            if mt.get('maintenance_date'):
                mt['maintenance_date'] = str(mt['maintenance_date'])

        return jsonify({
            'success': True,
            'tree': tree,
            'monitoring': monitoring,
            'maintenance': maintenance
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# -------------------------------------------------------------
# Plantation Management
# -------------------------------------------------------------
@main_bp.route('/plantation', methods=['GET', 'POST'])
@login_required
def plantation():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            event_name = request.form.get('event_name', '').strip()
            event_date = request.form.get('event_date', '').strip()
            location_id = request.form.get('location_id')
            trees_planted = request.form.get('trees_planted', '1').strip()
            organizer_name = request.form.get('organizer_name', '').strip()
            description = request.form.get('description', '').strip()

            if not event_name or not event_date or not organizer_name:
                flash("Please fill in event name, date, and organizer name.", "danger")
            else:
                try:
                    loc_val = int(location_id) if location_id and location_id.isdigit() else None
                    trees_val = int(trees_planted) if trees_planted.isdigit() else 1
                    modify_db("""
                        INSERT INTO plantation_events (event_name, event_date, location_id, trees_planted, organizer_name, description)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (event_name, event_date, loc_val, trees_val, organizer_name, description))
                    flash(f"Plantation event '{event_name}' recorded successfully!", "success")
                except Exception as e:
                    flash(f"Error adding event: {str(e)}", "danger")

        elif action == 'edit':
            event_id = request.form.get('event_id')
            event_name = request.form.get('event_name', '').strip()
            event_date = request.form.get('event_date', '').strip()
            location_id = request.form.get('location_id')
            trees_planted = request.form.get('trees_planted', '1').strip()
            organizer_name = request.form.get('organizer_name', '').strip()
            description = request.form.get('description', '').strip()

            try:
                loc_val = int(location_id) if location_id and location_id.isdigit() else None
                trees_val = int(trees_planted) if trees_planted.isdigit() else 1
                modify_db("""
                    UPDATE plantation_events
                    SET event_name = %s, event_date = %s, location_id = %s,
                        trees_planted = %s, organizer_name = %s, description = %s
                    WHERE id = %s
                """, (event_name, event_date, loc_val, trees_val, organizer_name, description, event_id))
                flash("Plantation event updated successfully!", "success")
            except Exception as e:
                flash(f"Error updating event: {str(e)}", "danger")

        elif action == 'delete':
            event_id = request.form.get('event_id')
            try:
                modify_db("DELETE FROM plantation_events WHERE id = %s", (event_id,))
                flash("Plantation event removed.", "info")
            except Exception as e:
                flash(f"Error removing event: {str(e)}", "danger")

        return redirect(url_for('main.plantation'))

    search = request.args.get('search', '').strip()
    events = []
    locations = []
    total_planted_events = 0

    try:
        query = """
            SELECT e.*, l.name as location_name, l.city as location_city
            FROM plantation_events e
            LEFT JOIN locations l ON e.location_id = l.id
            WHERE 1=1
        """
        params = []
        if search:
            query += " AND (e.event_name LIKE %s OR e.organizer_name LIKE %s)"
            params.extend([f"%{search}%", f"%{search}%"])

        query += " ORDER BY e.event_date DESC"
        events = query_db(query, tuple(params))
        locations = query_db("SELECT id, name FROM locations ORDER BY name ASC")

        total_planted_res = query_db("SELECT SUM(trees_planted) as total FROM plantation_events", one=True)
        if total_planted_res and total_planted_res['total']:
            total_planted_events = total_planted_res['total']
    except Exception as e:
        flash(f"Notice: {str(e)}", "warning")

    return render_template(
        'plantation.html',
        events=events,
        locations=locations,
        total_planted_events=total_planted_events,
        current_search=search
    )


# -------------------------------------------------------------
# Tree Monitoring Module
# -------------------------------------------------------------
@main_bp.route('/monitoring', methods=['GET', 'POST'])
@login_required
def monitoring():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            tree_id = request.form.get('tree_id')
            inspection_date = request.form.get('inspection_date', '').strip()
            height = request.form.get('height', '').strip()
            health_status = request.form.get('health_status', 'Healthy').strip()
            growth_progress = request.form.get('growth_progress', 'Normal').strip()
            watering_status = request.form.get('watering_status', 'Adequate').strip()
            disease_damage_notes = request.form.get('disease_damage_notes', '').strip()
            inspector_name = request.form.get('inspector_name', '').strip()

            if not tree_id or not inspection_date or not height or not inspector_name:
                flash("Please fill in Tree, Inspection Date, Height, and Inspector Name.", "danger")
            else:
                try:
                    # 1. Insert monitoring record
                    modify_db("""
                        INSERT INTO monitoring_records
                        (tree_id, inspection_date, height, health_status, growth_progress, watering_status, disease_damage_notes, inspector_name)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        int(tree_id), inspection_date, float(height), health_status,
                        growth_progress, watering_status, disease_damage_notes, inspector_name
                    ))

                    # 2. Update the parent tree's current_height and health_status
                    modify_db("""
                        UPDATE trees
                        SET current_height = %s, health_status = %s
                        WHERE id = %s
                    """, (float(height), health_status, int(tree_id)))

                    flash("Monitoring record added and tree current status updated!", "success")
                except Exception as e:
                    flash(f"Error recording inspection: {str(e)}", "danger")

        elif action == 'delete':
            record_id = request.form.get('record_id')
            try:
                modify_db("DELETE FROM monitoring_records WHERE id = %s", (record_id,))
                flash("Monitoring record deleted.", "info")
            except Exception as e:
                flash(f"Error deleting record: {str(e)}", "danger")

        return redirect(url_for('main.monitoring'))

    health_filter = request.args.get('health_status', '').strip()
    tree_filter = request.args.get('tree_id', '').strip()
    records = []
    trees = []

    try:
        query = """
            SELECT m.*, t.tree_code, t.name as tree_name, t.species, l.name as location_name
            FROM monitoring_records m
            JOIN trees t ON m.tree_id = t.id
            LEFT JOIN locations l ON t.location_id = l.id
            WHERE 1=1
        """
        params = []
        if health_filter:
            query += " AND m.health_status = %s"
            params.append(health_filter)
        if tree_filter:
            query += " AND m.tree_id = %s"
            params.append(tree_filter)

        query += " ORDER BY m.inspection_date DESC, m.id DESC"
        records = query_db(query, tuple(params))
        trees = query_db("SELECT id, tree_code, name, current_height, health_status FROM trees ORDER BY tree_code ASC")
    except Exception as e:
        flash(f"Notice: {str(e)}", "warning")

    return render_template(
        'monitoring.html',
        records=records,
        trees=trees,
        current_health=health_filter,
        current_tree=tree_filter
    )


# -------------------------------------------------------------
# Maintenance Module
# -------------------------------------------------------------
@main_bp.route('/maintenance', methods=['GET', 'POST'])
@login_required
def maintenance():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            tree_id = request.form.get('tree_id')
            maintenance_date = request.form.get('maintenance_date', '').strip()
            watering = 1 if request.form.get('watering') else 0
            fertilization = 1 if request.form.get('fertilization') else 0
            pruning = 1 if request.form.get('pruning') else 0
            disease_treatment = 1 if request.form.get('disease_treatment') else 0
            notes = request.form.get('notes', '').strip()
            performed_by = request.form.get('performed_by', '').strip()

            if not tree_id or not maintenance_date or not performed_by:
                flash("Please specify the tree, maintenance date, and personnel name.", "danger")
            else:
                try:
                    modify_db("""
                        INSERT INTO maintenance_records
                        (tree_id, maintenance_date, watering, fertilization, pruning, disease_treatment, notes, performed_by)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (int(tree_id), maintenance_date, watering, fertilization, pruning, disease_treatment, notes, performed_by))
                    flash("Maintenance activity logged successfully!", "success")
                except Exception as e:
                    flash(f"Error logging maintenance: {str(e)}", "danger")

        elif action == 'edit':
            record_id = request.form.get('record_id')
            tree_id = request.form.get('tree_id')
            maintenance_date = request.form.get('maintenance_date', '').strip()
            watering = 1 if request.form.get('watering') else 0
            fertilization = 1 if request.form.get('fertilization') else 0
            pruning = 1 if request.form.get('pruning') else 0
            disease_treatment = 1 if request.form.get('disease_treatment') else 0
            notes = request.form.get('notes', '').strip()
            performed_by = request.form.get('performed_by', '').strip()

            try:
                modify_db("""
                    UPDATE maintenance_records
                    SET tree_id = %s, maintenance_date = %s, watering = %s, fertilization = %s,
                        pruning = %s, disease_treatment = %s, notes = %s, performed_by = %s
                    WHERE id = %s
                """, (int(tree_id), maintenance_date, watering, fertilization, pruning, disease_treatment, notes, performed_by, record_id))
                flash("Maintenance record updated.", "success")
            except Exception as e:
                flash(f"Error updating maintenance: {str(e)}", "danger")

        elif action == 'delete':
            record_id = request.form.get('record_id')
            try:
                modify_db("DELETE FROM maintenance_records WHERE id = %s", (record_id,))
                flash("Maintenance record removed.", "info")
            except Exception as e:
                flash(f"Error deleting record: {str(e)}", "danger")

        return redirect(url_for('main.maintenance'))

    tree_filter = request.args.get('tree_id', '').strip()
    records = []
    trees = []

    try:
        query = """
            SELECT m.*, t.tree_code, t.name as tree_name, t.species, l.name as location_name
            FROM maintenance_records m
            JOIN trees t ON m.tree_id = t.id
            LEFT JOIN locations l ON t.location_id = l.id
            WHERE 1=1
        """
        params = []
        if tree_filter:
            query += " AND m.tree_id = %s"
            params.append(tree_filter)

        query += " ORDER BY m.maintenance_date DESC, m.id DESC"
        records = query_db(query, tuple(params))
        trees = query_db("SELECT id, tree_code, name FROM trees ORDER BY tree_code ASC")
    except Exception as e:
        flash(f"Notice: {str(e)}", "warning")

    return render_template('maintenance.html', records=records, trees=trees, current_tree=tree_filter)


# -------------------------------------------------------------
# Location Management
# -------------------------------------------------------------
@main_bp.route('/locations', methods=['GET', 'POST'])
@login_required
def locations():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            name = request.form.get('name', '').strip()
            city = request.form.get('city', '').strip()
            state = request.form.get('state', '').strip()
            country = request.form.get('country', 'India').strip()
            latitude = request.form.get('latitude', '0').strip()
            longitude = request.form.get('longitude', '0').strip()
            area_sqm = request.form.get('area_sqm', '0').strip()
            description = request.form.get('description', '').strip()

            if not name or not city or not state:
                flash("Please fill in location name, city, and state.", "danger")
            else:
                try:
                    modify_db("""
                        INSERT INTO locations (name, city, state, country, latitude, longitude, area_sqm, description)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        name, city, state, country,
                        float(latitude) if latitude else 0.0,
                        float(longitude) if longitude else 0.0,
                        float(area_sqm) if area_sqm else 0.0,
                        description
                    ))
                    flash(f"Location '{name}' added successfully!", "success")
                except Exception as e:
                    flash(f"Error adding location: {str(e)}", "danger")

        elif action == 'edit':
            loc_id = request.form.get('location_id')
            name = request.form.get('name', '').strip()
            city = request.form.get('city', '').strip()
            state = request.form.get('state', '').strip()
            country = request.form.get('country', 'India').strip()
            latitude = request.form.get('latitude', '0').strip()
            longitude = request.form.get('longitude', '0').strip()
            area_sqm = request.form.get('area_sqm', '0').strip()
            description = request.form.get('description', '').strip()

            try:
                modify_db("""
                    UPDATE locations
                    SET name = %s, city = %s, state = %s, country = %s,
                        latitude = %s, longitude = %s, area_sqm = %s, description = %s
                    WHERE id = %s
                """, (
                    name, city, state, country,
                    float(latitude) if latitude else 0.0,
                    float(longitude) if longitude else 0.0,
                    float(area_sqm) if area_sqm else 0.0,
                    description, loc_id
                ))
                flash(f"Location '{name}' updated successfully!", "success")
            except Exception as e:
                flash(f"Error updating location: {str(e)}", "danger")

        elif action == 'delete':
            loc_id = request.form.get('location_id')
            try:
                modify_db("DELETE FROM locations WHERE id = %s", (loc_id,))
                flash("Location removed.", "info")
            except Exception as e:
                flash(f"Error removing location: {str(e)}", "danger")

        return redirect(url_for('main.locations'))

    locations_list = []
    try:
        locations_list = query_db("""
            SELECT l.*,
                   COUNT(t.id) as tree_count,
                   SUM(CASE WHEN t.health_status = 'Healthy' THEN 1 ELSE 0 END) as healthy_count,
                   SUM(CASE WHEN t.health_status = 'Needs Attention' THEN 1 ELSE 0 END) as attention_count,
                   SUM(CASE WHEN t.health_status = 'Critical' THEN 1 ELSE 0 END) as critical_count,
                   SUM(CASE WHEN t.health_status = 'Dead' THEN 1 ELSE 0 END) as dead_count
            FROM locations l
            LEFT JOIN trees t ON l.id = t.location_id
            GROUP BY l.id
            ORDER BY l.name ASC
        """)
    except Exception as e:
        flash(f"Notice: {str(e)}", "warning")

    return render_template('locations.html', locations=locations_list)


# -------------------------------------------------------------
# Reports and Analytics
# -------------------------------------------------------------
@main_bp.route('/reports')
@login_required
def reports():
    report_data = {
        'total_trees': 0,
        'healthy_trees': 0,
        'attention_trees': 0,
        'critical_trees': 0,
        'dead_trees': 0,
        'survival_rate': 100.0,
        'species_summary': [],
        'location_summary': [],
        'monthly_summary': []
    }
    try:
        total_res = query_db("SELECT COUNT(*) as cnt FROM trees", one=True)
        total_trees = total_res['cnt'] if total_res and total_res.get('cnt') else 0

        dead_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Dead'", one=True)
        dead_trees = dead_res['cnt'] if dead_res and dead_res.get('cnt') else 0

        healthy_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Healthy'", one=True)
        healthy_trees = healthy_res['cnt'] if healthy_res and healthy_res.get('cnt') else 0

        attention_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Needs Attention'", one=True)
        attention_trees = attention_res['cnt'] if attention_res and attention_res.get('cnt') else 0

        critical_res = query_db("SELECT COUNT(*) as cnt FROM trees WHERE health_status = 'Critical'", one=True)
        critical_trees = critical_res['cnt'] if critical_res and critical_res.get('cnt') else 0

        survival_rate = round(((total_trees - dead_trees) / total_trees) * 100, 1) if total_trees > 0 else 100.0

        species_summary = query_db("""
            SELECT species,
                   COUNT(*) as tree_count,
                   ROUND((COUNT(*) / %s) * 100, 1) as percentage,
                   ROUND(AVG(current_height), 2) as avg_height
            FROM trees
            GROUP BY species
            ORDER BY tree_count DESC
        """, (total_trees if total_trees > 0 else 1,))

        location_summary = query_db("""
            SELECT l.name, l.city, l.state,
                   COUNT(t.id) as total_trees,
                   SUM(CASE WHEN t.health_status = 'Healthy' THEN 1 ELSE 0 END) as healthy,
                   SUM(CASE WHEN t.health_status = 'Dead' THEN 1 ELSE 0 END) as dead,
                   ROUND((SUM(CASE WHEN t.health_status != 'Dead' THEN 1 ELSE 0 END) / NULLIF(COUNT(t.id), 0)) * 100, 1) as survival
            FROM locations l
            LEFT JOIN trees t ON l.id = t.location_id
            GROUP BY l.id
            ORDER BY total_trees DESC
        """)

        monthly_summary = query_db("""
            SELECT DATE_FORMAT(plantation_date, '%Y-%m') as period,
                   DATE_FORMAT(plantation_date, '%M %Y') as period_name,
                   COUNT(*) as planted
            FROM trees
            GROUP BY period, period_name
            ORDER BY period DESC
        """)

        report_data = {
            'total_trees': total_trees,
            'healthy_trees': healthy_trees,
            'attention_trees': attention_trees,
            'critical_trees': critical_trees,
            'dead_trees': dead_trees,
            'survival_rate': survival_rate,
            'species_summary': species_summary or [],
            'location_summary': location_summary or [],
            'monthly_summary': monthly_summary or []
        }
    except Exception as e:
        flash(f"Notice: {str(e)}", "warning")

    return render_template('reports.html', report=report_data)


@main_bp.route('/reports/export-csv')
@login_required
def export_csv():
    """
    Stream trees or monitoring dataset as downloadable CSV file.
    """
    report_type = request.args.get('type', 'trees')

    output = io.StringIO()
    writer = csv.writer(output)

    try:
        if report_type == 'trees':
            trees = query_db("""
                SELECT t.tree_code, t.name, t.species, t.plantation_date, l.name as location,
                       t.initial_height, t.current_height, t.health_status, t.watering_frequency
                FROM trees t
                LEFT JOIN locations l ON t.location_id = l.id
                ORDER BY t.id ASC
            """) or []
            writer.writerow(['Tree Code', 'Name', 'Species', 'Plantation Date', 'Location', 'Initial Height (m)', 'Current Height (m)', 'Health Status', 'Watering Frequency'])
            for row in trees:
                writer.writerow([
                    row['tree_code'], row['name'], row['species'], str(row['plantation_date']),
                    row['location'] or 'N/A', row['initial_height'], row['current_height'],
                    row['health_status'], row['watering_frequency']
                ])
            filename = f"trees_report_{datetime.date.today()}.csv"

        elif report_type == 'monitoring':
            records = query_db("""
                SELECT t.tree_code, t.name as tree_name, m.inspection_date, m.height,
                       m.health_status, m.growth_progress, m.watering_status, m.inspector_name, m.disease_damage_notes
                FROM monitoring_records m
                JOIN trees t ON m.tree_id = t.id
                ORDER BY m.inspection_date DESC
            """) or []
            writer.writerow(['Tree Code', 'Tree Name', 'Inspection Date', 'Height (m)', 'Health Status', 'Growth Progress', 'Watering Status', 'Inspector', 'Notes'])
            for row in records:
                writer.writerow([
                    row['tree_code'], row['tree_name'], str(row['inspection_date']),
                    row['height'], row['health_status'], row['growth_progress'],
                    row['watering_status'], row['inspector_name'], row['disease_damage_notes']
                ])
            filename = f"monitoring_report_{datetime.date.today()}.csv"

        else:
            records = query_db("""
                SELECT t.tree_code, t.name as tree_name, m.maintenance_date,
                       m.watering, m.fertilization, m.pruning, m.disease_treatment, m.performed_by, m.notes
                FROM maintenance_records m
                JOIN trees t ON m.tree_id = t.id
                ORDER BY m.maintenance_date DESC
            """) or []
            writer.writerow(['Tree Code', 'Tree Name', 'Date', 'Watering', 'Fertilization', 'Pruning', 'Disease Treatment', 'Performed By', 'Notes'])
            for row in records:
                writer.writerow([
                    row['tree_code'], row['tree_name'], str(row['maintenance_date']),
                    'Yes' if row['watering'] else 'No', 'Yes' if row['fertilization'] else 'No',
                    'Yes' if row['pruning'] else 'No', 'Yes' if row['disease_treatment'] else 'No',
                    row['performed_by'], row['notes']
                ])
            filename = f"maintenance_report_{datetime.date.today()}.csv"
    except Exception as e:
        # If DB is not connected, output CSV header with notice
        if report_type == 'trees':
            writer.writerow(['Tree Code', 'Name', 'Species', 'Plantation Date', 'Location', 'Initial Height (m)', 'Current Height (m)', 'Health Status', 'Watering Frequency'])
            writer.writerow(['NOTICE', f'Database offline: {e}', '', '', '', '', '', '', ''])
            filename = f"trees_report_{datetime.date.today()}.csv"
        elif report_type == 'monitoring':
            writer.writerow(['Tree Code', 'Tree Name', 'Inspection Date', 'Height (m)', 'Health Status', 'Growth Progress', 'Watering Status', 'Inspector', 'Notes'])
            writer.writerow(['NOTICE', f'Database offline: {e}', '', '', '', '', '', '', ''])
            filename = f"monitoring_report_{datetime.date.today()}.csv"
        else:
            writer.writerow(['Tree Code', 'Tree Name', 'Date', 'Watering', 'Fertilization', 'Pruning', 'Disease Treatment', 'Performed By', 'Notes'])
            writer.writerow(['NOTICE', f'Database offline: {e}', '', '', '', '', '', '', ''])
            filename = f"maintenance_report_{datetime.date.today()}.csv"

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )
