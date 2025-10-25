import unittest
import os
import tempfile
from app import app, db, User, OnboardingTask

class OnboardingAssistantTestCase(unittest.TestCase):
    def setUp(self):
        """Set up test database and client."""
        self.db_fd, app.config['DATABASE_URL'] = tempfile.mkstemp()
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.app = app.test_client()
        
        with app.app_context():
            db.create_all()
    
    def tearDown(self):
        """Clean up after tests."""
        os.close(self.db_fd)
        os.unlink(app.config['DATABASE_URL'])
    
    def test_index_page(self):
        """Test that the index page loads correctly."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome to Onboarding Assistant', response.data)
    
    def test_login_page(self):
        """Test that the login page loads correctly."""
        response = self.app.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Sign In', response.data)
    
    def test_register_page(self):
        """Test that the register page loads correctly."""
        response = self.app.get('/register')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Create Account', response.data)
    
    def test_user_registration(self):
        """Test user registration functionality."""
        with app.app_context():
            response = self.app.post('/register', data={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'testpassword'
            }, follow_redirects=True)
            
            # Check if user was created
            user = User.query.filter_by(username='testuser').first()
            self.assertIsNotNone(user)
            self.assertEqual(user.email, 'test@example.com')
    
    def test_user_login(self):
        """Test user login functionality."""
        with app.app_context():
            # Create a test user
            user = User(username='testuser', email='test@example.com')
            user.set_password('testpassword')
            db.session.add(user)
            db.session.commit()
            
            # Test login
            response = self.app.post('/login', data={
                'username': 'testuser',
                'password': 'testpassword'
            }, follow_redirects=True)
            
            self.assertEqual(response.status_code, 200)
    
    def test_task_creation(self):
        """Test task creation functionality."""
        with app.app_context():
            # Create a test user
            user = User(username='testuser', email='test@example.com')
            user.set_password('testpassword')
            db.session.add(user)
            db.session.commit()
            
            # Login the user
            with self.app.session_transaction() as sess:
                sess['_user_id'] = str(user.id)
                sess['_fresh'] = True
            
            # Create a task
            response = self.app.post('/tasks', data={
                'title': 'Test Task',
                'description': 'This is a test task',
                'category': 'Training',
                'priority': 'high'
            }, follow_redirects=True)
            
            self.assertEqual(response.status_code, 200)
            
            # Check if task was created
            task = OnboardingTask.query.filter_by(title='Test Task').first()
            self.assertIsNotNone(task)
            self.assertEqual(task.user_id, user.id)

if __name__ == '__main__':
    unittest.main()
