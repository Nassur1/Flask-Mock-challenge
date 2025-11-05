from flask import Blueprint, request, jsonify
from models import db, Camper, Activity, Signup
from sqlalchemy.exc import IntegrityError

routes_bp = Blueprint('routes', __name__)

@routes_bp.route('/campers', methods=['GET'])
def get_campers():
    campers = Camper.query.all()
    return jsonify([camper.to_dict() for camper in campers])

@routes_bp.route('/campers/<int:id>', methods=['GET'])
def get_camper(id):
    camper = Camper.query.get(id)
    if not camper:
        return jsonify({'error': 'Camper not found'}), 404
    return jsonify(camper.to_dict(include_signups=True))

@routes_bp.route('/campers', methods=['POST'])
def create_camper():
    data = request.get_json()
    try:
        camper = Camper(name=data['name'], age=data['age'])
        db.session.add(camper)
        db.session.commit()
        return jsonify(camper.to_dict()), 201
    except (ValueError, KeyError) as e:
        db.session.rollback()
        return jsonify({'errors': [str(e)]}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'errors': ['Validation error']}), 400

@routes_bp.route('/campers/<int:id>', methods=['PATCH'])
def update_camper(id):
    camper = Camper.query.get(id)
    if not camper:
        return jsonify({'error': 'Camper not found'}), 404

    data = request.get_json()
    try:
        if 'name' in data:
            camper.name = data['name']
        if 'age' in data:
            camper.age = data['age']
        db.session.commit()
        return jsonify(camper.to_dict()), 202
    except (ValueError, KeyError) as e:
        db.session.rollback()
        return jsonify({'errors': [str(e)]}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'errors': ['Validation error']}), 400

@routes_bp.route('/activities', methods=['GET'])
def get_activities():
    activities = Activity.query.all()
    return jsonify([activity.to_dict() for activity in activities])

@routes_bp.route('/activities/<int:id>', methods=['DELETE'])
def delete_activity(id):
    activity = Activity.query.get(id)
    if not activity:
        return jsonify({'error': 'Activity not found'}), 404

    db.session.delete(activity)
    db.session.commit()
    return '', 204

@routes_bp.route('/signups', methods=['POST'])
def create_signup():
    data = request.get_json()
    try:
        signup = Signup(
            camper_id=data['camper_id'],
            activity_id=data['activity_id'],
            time=data['time']
        )
        db.session.add(signup)
        db.session.commit()
        return jsonify(signup.to_dict()), 201
    except (ValueError, KeyError) as e:
        db.session.rollback()
        return jsonify({'errors': [str(e)]}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'errors': ['Validation error']}), 400
