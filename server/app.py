
import os
from flask import Flask, jsonify, make_response, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import *  

from schemas import (
    ExerciseDetailSchema,
    ExerciseSchema,
    WorkoutDetailSchema,
    WorkoutExerciseSchema,
    WorkoutSchema,
)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URI", "sqlite:///app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.json.compact = False 

migrate = Migrate(app, db)
db.init_app(app)

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
exercise_detail_schema = ExerciseDetailSchema()
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
workout_detail_schema = WorkoutDetailSchema()
workout_exercise_schema = WorkoutExerciseSchema()


def error(message, status):
    return make_response(jsonify({"error": message}), status)


def get_or_404(model, record_id):
    return db.session.get(model, record_id)


def save_new(obj):
    try:
        db.session.add(obj)
        db.session.commit()
    except IntegrityError as e:  
        db.session.rollback()
        return error(f"Database constraint failed: {e.orig}", 400)
    return None


@app.route("/")
def index():
    return {"message": "Workout API is running. See README.md for the endpoints."}


@app.route("/workouts", methods=["GET"])
def get_workouts():
    workouts = Workout.query.all()
    return make_response(jsonify(workouts_schema.dump(workouts)), 200)


@app.route("/workouts/<int:id>", methods=["GET"])
def get_workout(id):
    workout = get_or_404(Workout, id)
    if not workout:
        return error("Workout not found", 404)
    return make_response(jsonify(workout_detail_schema.dump(workout)), 200)


@app.route("/workouts", methods=["POST"])
def create_workout():
    try:
        data = workout_schema.load(request.get_json(silent=True) or {})  
        workout = Workout(**data) 
    except ValidationError as err:
        return error(err.messages, 400)
    except ValueError as err:
        return error(str(err), 400)

    failure = save_new(workout)
    if failure:
        return failure
    return make_response(jsonify(workout_schema.dump(workout)), 201)


@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    workout = get_or_404(Workout, id)
    if not workout:
        return error("Workout not found", 404)
    db.session.delete(workout)  
    db.session.commit()
    return make_response("", 204)


@app.route("/exercises", methods=["GET"])
def get_exercises():
    exercises = Exercise.query.all()
    return make_response(jsonify(exercises_schema.dump(exercises)), 200)


@app.route("/exercises/<int:id>", methods=["GET"])
def get_exercise(id):
    exercise = get_or_404(Exercise, id)
    if not exercise:
        return error("Exercise not found", 404)
    return make_response(jsonify(exercise_detail_schema.dump(exercise)), 200)


@app.route("/exercises", methods=["POST"])
def create_exercise():
    try:
        data = exercise_schema.load(request.get_json(silent=True) or {})
        exercise = Exercise(**data)
    except ValidationError as err:
        return error(err.messages, 400)
    except ValueError as err:
        return error(str(err), 400)

    failure = save_new(exercise)
    if failure:
        return failure
    return make_response(jsonify(exercise_schema.dump(exercise)), 201)


@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercise(id):
    exercise = get_or_404(Exercise, id)
    if not exercise:
        return error("Exercise not found", 404)
    db.session.delete(exercise)  
    db.session.commit()
    return make_response("", 204)


@app.route(
    "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
    methods=["POST"],
)
def add_exercise_to_workout(workout_id, exercise_id):
    workout = get_or_404(Workout, workout_id)
    if not workout:
        return error("Workout not found", 404)
    exercise = get_or_404(Exercise, exercise_id)
    if not exercise:
        return error("Exercise not found", 404)

    try:
        data = workout_exercise_schema.load(request.get_json(silent=True) or {})
        workout_exercise = WorkoutExercise(workout=workout, exercise=exercise, **data)
    except ValidationError as err:
        return error(err.messages, 400)
    except ValueError as err:
        return error(str(err), 400)

    failure = save_new(workout_exercise)
    if failure:
        return failure
    return make_response(jsonify(workout_exercise_schema.dump(workout_exercise)), 201)


if __name__ == "__main__":
    app.run(port=5555, debug=True)