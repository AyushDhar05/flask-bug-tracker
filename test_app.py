import pytest
from app import app, db, Bug
from datetime import datetime, timezone

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

@pytest.fixture
def test_bug(client):
    with app.app_context():
        bug = Bug(title="Test Bug")
        db.session.add(bug)
        db.session.commit()
        return bug.id

def test_status_change(client, test_bug):
    """Test that a bug's status can be successfully changed from one state to another."""
    response = client.post(f'/update_status/{test_bug}', data={'status': 'In Progress'})
    assert response.status_code == 302
    
    with app.app_context():
        bug = db.session.get(Bug, test_bug)
        assert bug.status == 'In Progress'
        assert bug.completion_date is None

def test_status_done_sets_completion_date(client, test_bug):
    """Test that changing a bug's status to 'Done' correctly sets the completion date."""
    response = client.post(f'/update_status/{test_bug}', data={'status': 'Done'})
    assert response.status_code == 302
    
    with app.app_context():
        bug = db.session.get(Bug, test_bug)
        assert bug.status == 'Done'
        assert bug.completion_date is not None

def test_status_away_from_done_clears_completion_date(client, test_bug):
    """Test that changing a bug's status away from 'Done' correctly clears the completion date."""
    # First, change to 'Done' to set the completion date
    client.post(f'/update_status/{test_bug}', data={'status': 'Done'})
    
    # Then, change back to another status
    response = client.post(f'/update_status/{test_bug}', data={'status': 'Not Needed'})
    assert response.status_code == 302
    
    with app.app_context():
        bug = db.session.get(Bug, test_bug)
        assert bug.status == 'Not Needed'
        assert bug.completion_date is None
