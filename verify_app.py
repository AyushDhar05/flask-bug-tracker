from app import app, db, Bug
from datetime import datetime, timezone

def verify():
    # Use a single context for the entire verification process
    with app.app_context():
        # Step 1: Initialize Database
        db.drop_all()
        db.create_all()
        
        new_bug = Bug(title="Test Bug")
        db.session.add(new_bug)
        db.session.commit()
        bug_id = new_bug.id
        print(f"Database initialized. Bug created with ID: {bug_id}")

        # Step 2: Test update_status route using test_client
        # Note: client.post will create its own internal app context
        with app.test_client() as client:
            print("Testing POST to /update_status/...")
            response = client.post(f'/update_status/{bug_id}', data={'status': 'Done'}, follow_redirects=True)
            assert response.status_code == 200
            print("Response received successfully.")

        # Step 3: Verify results
        # We must expire the session to ensure we fetch fresh data from DB after the client's request
        db.session.expire_all()
        bug = db.session.get(Bug, bug_id)
        assert bug.status == "Done"
        assert bug.completion_date is not None
        print("Verification: Status 'Done' and Completion Date set.")

        # Test reverting
        with app.test_client() as client:
            print("Testing reversion to 'In Progress'...")
            client.post(f'/update_status/{bug_id}', data={'status': 'In Progress'}, follow_redirects=True)
        
        db.session.expire_all()
        bug = db.session.get(Bug, bug_id)
        assert bug.status == "In Progress"
        assert bug.completion_date is None
        print("Verification: Reverting status clears completion_date.")

        # Step 4: Test update_bug route (Title only)
        print("Testing POST to /update/ (Title change)...")
        client.post(f'/update/{bug_id}', data={'title': 'Updated Title'}, follow_redirects=True)
        db.session.refresh(bug)
        assert bug.title == 'Updated Title'
        print("Verification: Title updated successfully via /update route.")

        print("\nAll verifications passed!")
if __name__ == "__main__":
    verify()
