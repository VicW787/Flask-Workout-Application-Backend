from datetime import date

from app import app
from models import *

with app.app_context():
    print("Clearing old data...")
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    print("Creating exercises...")
    pushup = Exercise(name="Push-up", category="strength", equipment_needed=False)
    squat = Exercise(name="Barbell Squat", category="strength", equipment_needed=True)
    plank = Exercise(name="Plank", category="strength", equipment_needed=False)
    running = Exercise(name="Treadmill Run", category="cardio", equipment_needed=True)
    stretch = Exercise(name="Hamstring Stretch", category="flexibility", equipment_needed=False)
    db.session.add_all([pushup, squat, plank, running, stretch])

    print("Creating workouts...")
    w1 = Workout(date=date(2026, 12, 1), duration_minutes=45, notes="Full body strength day")
    w2 = Workout(date=date(2026, 12, 3), duration_minutes=30, notes="Cardio and cooldown")
    w3 = Workout(date=date(2026, 12, 5), duration_minutes=20)
    db.session.add_all([w1, w2, w3])
    db.session.commit()  # commit now so every row has an id

    print("Linking exercises to workouts...")
    links = [
        WorkoutExercise(workout=w1, exercise=pushup, reps=15, sets=3),
        WorkoutExercise(workout=w1, exercise=squat, reps=8, sets=4),
        WorkoutExercise(workout=w1, exercise=plank, duration_seconds=60),
        WorkoutExercise(workout=w2, exercise=running, duration_seconds=1200),
        WorkoutExercise(workout=w2, exercise=stretch, duration_seconds=300),
        WorkoutExercise(workout=w3, exercise=pushup, reps=20, sets=2),
        WorkoutExercise(workout=w3, exercise=plank, duration_seconds=90),
    ]
    db.session.add_all(links)
    db.session.commit()

    print(
        f"Done! {Exercise.query.count()} exercises, {Workout.query.count()} workouts, "
        f"{WorkoutExercise.query.count()} workout_exercises."
    )

    
