import pytest
from server.app import app, db
from server.models import Camper, Activity, Signup

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()

def test_get_campers(client):
    response = client.get('/campers')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)

def test_get_camper(client):
    with app.app_context():
        camper = Camper(name="Test Camper", age=10)
        db.session.add(camper)
        db.session.commit()
        camper_id = camper.id

    response = client.get(f'/campers/{camper_id}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['name'] == "Test Camper"
    assert data['age'] == 10

def test_get_camper_not_found(client):
    response = client.get('/campers/999')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data

def test_create_camper(client):
    data = {'name': 'New Camper', 'age': 12}
    response = client.post('/campers', json=data)
    assert response.status_code == 201
    camper_data = response.get_json()
    assert camper_data['name'] == 'New Camper'
    assert camper_data['age'] == 12

def test_create_camper_invalid_age(client):
    data = {'name': 'Invalid Camper', 'age': 25}
    response = client.post('/campers', json=data)
    assert response.status_code == 400
    error_data = response.get_json()
    assert 'errors' in error_data

def test_create_camper_missing_name(client):
    data = {'age': 12}
    response = client.post('/campers', json=data)
    assert response.status_code == 400
    error_data = response.get_json()
    assert 'errors' in error_data

def test_update_camper(client):
    with app.app_context():
        camper = Camper(name="Update Camper", age=10)
        db.session.add(camper)
        db.session.commit()
        camper_id = camper.id

    data = {'name': 'Updated Camper', 'age': 11}
    response = client.patch(f'/campers/{camper_id}', json=data)
    assert response.status_code == 202
    camper_data = response.get_json()
    assert camper_data['name'] == 'Updated Camper'
    assert camper_data['age'] == 11

def test_update_camper_not_found(client):
    data = {'name': 'Nonexistent'}
    response = client.patch('/campers/999', json=data)
    assert response.status_code == 404
    error_data = response.get_json()
    assert 'error' in error_data

def test_update_camper_invalid_age(client):
    with app.app_context():
        camper = Camper(name="Invalid Update", age=10)
        db.session.add(camper)
        db.session.commit()
        camper_id = camper.id

    data = {'age': 30}
    response = client.patch(f'/campers/{camper_id}', json=data)
    assert response.status_code == 400
    error_data = response.get_json()
    assert 'errors' in error_data

def test_get_activities(client):
    response = client.get('/activities')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)

def test_delete_activity(client):
    with app.app_context():
        activity = Activity(name="Test Activity", difficulty=2)
        db.session.add(activity)
        db.session.commit()
        activity_id = activity.id

    response = client.delete(f'/activities/{activity_id}')
    assert response.status_code == 204

    # Verify deletion
    with app.app_context():
        deleted_activity = Activity.query.get(activity_id)
        assert deleted_activity is None

def test_delete_activity_not_found(client):
    response = client.delete('/activities/999')
    assert response.status_code == 404
    error_data = response.get_json()
    assert 'error' in error_data

def test_create_signup(client):
    with app.app_context():
        camper = Camper(name="Signup Camper", age=10)
        activity = Activity(name="Signup Activity", difficulty=1)
        db.session.add_all([camper, activity])
        db.session.commit()
        camper_id = camper.id
        activity_id = activity.id

    data = {'camper_id': camper_id, 'activity_id': activity_id, 'time': 10}
    response = client.post('/signups', json=data)
    assert response.status_code == 201
    signup_data = response.get_json()
    assert signup_data['camper_id'] == camper_id
    assert signup_data['activity_id'] == activity_id
    assert signup_data['time'] == 10

def test_create_signup_invalid_time(client):
    with app.app_context():
        camper = Camper(name="Invalid Signup Camper", age=10)
        activity = Activity(name="Invalid Signup Activity", difficulty=1)
        db.session.add_all([camper, activity])
        db.session.commit()
        camper_id = camper.id
        activity_id = activity.id

    data = {'camper_id': camper_id, 'activity_id': activity_id, 'time': 25}
    response = client.post('/signups', json=data)
    assert response.status_code == 400
    error_data = response.get_json()
    assert 'errors' in error_data

def test_create_signup_missing_data(client):
    data = {'camper_id': 1, 'activity_id': 1}
    response = client.post('/signups', json=data)
    assert response.status_code == 400
    error_data = response.get_json()
    assert 'errors' in error_data
