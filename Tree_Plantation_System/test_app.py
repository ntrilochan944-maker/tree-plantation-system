"""
Automated Test Suite for Tree Plantation and Monitoring System
Validates routes, templates, authentication, and API endpoints using Flask test client.
"""

import sys
import unittest
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app import app
from backend.database import check_connection


class TreePlantationSystemTests(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

    def test_01_database_connectivity(self):
        """Check if MySQL connection status can be verified."""
        ok, msg = check_connection()
        print(f"\n[Test] Database check: ok={ok}, msg={msg}")

    def test_02_login_redirect(self):
        """Root route should redirect unauthenticated users to /auth/login."""
        response = self.client.get('/', follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/auth/login' in response.headers['Location'] or '/login' in response.headers['Location'])

    def test_03_login_page_renders(self):
        """Login page should render successfully with form elements."""
        response = self.client.get('/auth/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'TreePlant Monitor', response.data)
        self.assertIn(b'Admin Username', response.data)
        self.assertIn(b'admin / admin123', response.data)

    def test_04_protected_routes_require_login(self):
        """Visiting dashboard, trees, monitoring etc. without session should redirect to login."""
        protected_urls = ['/dashboard', '/trees', '/trees/add', '/plantation', '/monitoring', '/maintenance', '/locations', '/reports']
        for url in protected_urls:
            resp = self.client.get(url, follow_redirects=False)
            self.assertEqual(resp.status_code, 302, f"Expected 302 redirect for {url}")
            self.assertIn('/auth/login', resp.headers['Location'])

    def test_05_session_login_and_dashboard(self):
        """Simulate logged in session and test dashboard rendering."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'
            sess['admin_name'] = 'System Administrator'
            sess['admin_role'] = 'Super Administrator'

        # Test Dashboard
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Plantation Executive Dashboard', resp.data)
        self.assertIn(b'Total Trees Planted', resp.data)
        self.assertIn(b'monthlyPlantationChart', resp.data)

    def test_06_dashboard_charts_api(self):
        """Test the Chart.js JSON API endpoint."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/api/dashboard/charts')
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.is_json)
        json_data = resp.get_json()
        self.assertIn('monthly', json_data)
        self.assertIn('health', json_data)
        self.assertIn('growth', json_data)
        self.assertIn('locations', json_data)

    def test_07_trees_catalog_view(self):
        """Test trees list view with filters."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/trees')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Tree Inventory', resp.data)
        self.assertIn(b'Trees Catalog', resp.data)

    def test_08_add_tree_form_render(self):
        """Test tree registration form page."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/trees/add')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Tree Registration', resp.data)
        self.assertIn(b'Watering Frequency', resp.data)

    def test_09_plantation_events_view(self):
        """Test plantation events page."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/plantation')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Plantation Drives', resp.data)

    def test_10_monitoring_view(self):
        """Test tree monitoring page."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/monitoring')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Tree Monitoring', resp.data)

    def test_11_maintenance_view(self):
        """Test maintenance module page."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/maintenance')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Tree Maintenance', resp.data)

    def test_12_locations_view(self):
        """Test locations module page."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/locations')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Plantation Sites', resp.data)

    def test_13_reports_and_csv_export(self):
        """Test reports page and CSV export streaming."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1
            sess['admin_username'] = 'admin'

        resp = self.client.get('/reports')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Ecological Analytics', resp.data)

        # Test CSV Export
        csv_resp = self.client.get('/reports/export-csv?type=trees')
        self.assertEqual(csv_resp.status_code, 200)
        self.assertEqual(csv_resp.mimetype, 'text/csv')
        self.assertIn(b'Tree Code,Name,Species', csv_resp.data)

    def test_14_logout(self):
        """Test logout clears session and redirects to login."""
        with self.client.session_transaction() as sess:
            sess['admin_id'] = 1

        resp = self.client.get('/auth/logout', follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'You have been logged out securely.', resp.data)


if __name__ == '__main__':
    unittest.main(verbosity=2)
