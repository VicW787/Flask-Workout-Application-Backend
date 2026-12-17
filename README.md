# Flask-Workout-Application-Backend
# Workout Tracker API

A backend REST API for a personal-trainer workout app, built with **Flask**, **SQLAlchemy** and **Marshmallow**.

## Description

Trainers can create **workouts** and a reusable library of **exercises**, then attach exercises to workouts with the
number of **reps / sets** or a **duration** for each one.

- An **Exercise** (e.g. "Push-up") is created once and can be reused in many workouts.
- A **Workout** is one training session (date, length in minutes, optional notes).
- A **WorkoutExercise** is the join table linking the two, and stores `reps`, `sets` and `duration_seconds`.

```
Workout 1 ---- many WorkoutExercises ---- many 1 Exercise
```

### Validation (three layers)

| Layer | What it does | Examples in this project |
|-------|--------------|--------------------------|
| **Table constraints** (database) | Last line of defence, enforced by SQLite itself | unique exercise name, `NOT NULL`, `duration_minutes > 0`, `reps/sets/duration > 0`, category must be in an allowed list, a workout-exercise needs reps+sets **or** a duration |
| **Model validations** (`@validates`) | Python checks when you set a value | name not blank, category allowed, duration positive whole number, notes <= 500 chars, reps/sets/duration positive |
| **Schema validations** (Marshmallow) | Checks incoming JSON before it reaches the model | required fields, `OneOf` category, `Range` limits, valid `YYYY-MM-DD` date, `@validates_schema` rule for reps+sets or duration |

## Project structure

```
workout-api/
├── Pipfile              
├── README.md
├── .gitignore
└── server/
    ├── app.py           
    ├── models.py        
    ├── schemas.py       
    ├── seed.py          
    ├── test_app.py      
    └── migrations/      
```

## Installation

You need Python 3, Git and Pipenv installed (works on Linux, macOS, or Windows via WSL).

```
1. Get the code
git clone https://github.com/VicW787/Flask-Workout-Application-Backend.git
cd Flask-Workout-Application-Backend

2. Install the packages and open the virtual environment
pipenv install
pipenv shell

3. Move into the server folder (all remaining commands run from here)
cd server

4. Tell Flask where the app is
export FLASK_APP=app.py

5. Create the database tables from the existing migration
flask db upgrade head

6. Fill the database with example data
python seed.py
```


## Run the app

```
>From inside server/ with the virtual environment active, run:
  flask run --port 5555
```

The API is now at `http://localhost:5555`. Stop it with `Ctrl + C`.
(Running `python app.py` also works and uses port 5555 with debug mode on.)

## Run the tests

```
>Inside server/ run:
  python -m unittest -v
```

The tests use a temporary in-memory database, so your real data is never touched.

## Endpoints

| Method | URL | Description | Success |
|--------|-----|-------------|---------|
| GET | `/workouts` | List all workouts | 200 |
| GET | `/workouts/<id>` | One workout with its exercises, including reps/sets/duration | 200 |
| POST | `/workouts` | Create a workout | 201 |
| DELETE | `/workouts/<id>` | Delete a workout and its WorkoutExercises | 204 |
| GET | `/exercises` | List all exercises | 200 |
| GET | `/exercises/<id>` | One exercise with the workouts it appears in | 200 |
| POST | `/exercises` | Create an exercise | 201 |
| DELETE | `/exercises/<id>` | Delete an exercise and its WorkoutExercises | 204 |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout with reps/sets/duration | 201 |

Errors return JSON like `{"error": "..."}` with status **400** (bad data) or **404** (not found).

### Example requests

Create a workout:
```bash
curl -X POST http://localhost:5555/workouts \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-12-10", "duration_minutes": 50, "notes": "Leg day"}'
```

Create an exercise (`category` must be one of: strength, cardio, flexibility, balance, mobility):
```
curl -X POST http://localhost:5555/exercises \
  -H "Content-Type: application/json" \
  -d '{"name": "Lunge", "category": "strength", "equipment_needed": false}'
```

Add exercise 6 to workout 4 (either reps + sets, or a duration):
```
curl -X POST http://localhost:5555/workouts/4/exercises/6/workout_exercises \
  -H "Content-Type: application/json" \
  -d '{"reps": 12, "sets": 3}'
```

See a validation error (bad category):
```
curl -X POST http://localhost:5555/exercises \
  -H "Content-Type: application/json" \
  -d '{"name": "Burpee", "category": "party"}'
```

Delete a workout:
```
curl -X DELETE http://localhost:5555/workouts/4
```

## Checking things in the Flask shell

```
flask shell
```

```python
>>> w = Workout.query.first()
>>> w.exercises            
>>> Exercise(name="", category="cardio")      
```

## Packages

Flask 2.2.2, Flask-Migrate 3.1.0, Flask-SQLAlchemy 3.0.3, Werkzeug 2.2.2, Marshmallow 3.20.1, ipdb 0.13.9.