import os
import unittest
from datetime import date

os.environ["DATABASE_URI"] = "sqlite:///:memory:"  # must be set BEFORE importing app

from app import app  # noqa: E402
from models import Exercise, Workout, WorkoutExercise, db  # noqa: E402
from sqlalchemy.exc import IntegrityError  # noqa: E402


class BaseTest(unittest.TestCase):
    def setUp(self):
        self.ctx = app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()


class ModelTests(BaseTest):
    def test_blank_exercise_name_rejected(self):
        with self.assertRaises(ValueError):
            Exercise(name="   ", category="cardio")

    def test_bad_category_rejected(self):
        with self.assertRaises(ValueError):
            Exercise(name="Dance", category="party")

    def test_negative_duration_rejected(self):
        with self.assertRaises(ValueError):
            Workout(date=date(2026, 1, 1), duration_minutes=-5)

    def test_duplicate_exercise_name_blocked_by_table_constraint(self):
        db.session.add(Exercise(name="Row", category="strength"))
        db.session.add(Exercise(name="Row", category="strength"))
        with self.assertRaises(IntegrityError):
            db.session.commit()
        db.session.rollback()

    def test_workout_exercise_needs_a_measurement(self):
        w = Workout(date=date(2026, 1, 1), duration_minutes=30)
        e = Exercise(name="Lunge", category="strength")
        db.session.add(WorkoutExercise(workout=w, exercise=e))  # no reps/sets/duration
        with self.assertRaises(IntegrityError):
            db.session.commit()
        db.session.rollback()

    def test_relationships(self):
        w = Workout(date=date(2026, 1, 1), duration_minutes=30)
        e = Exercise(name="Lunge", category="strength")
        db.session.add(WorkoutExercise(workout=w, exercise=e, reps=10, sets=3))
        db.session.commit()
        self.assertEqual(w.exercises[0].name, "Lunge")
        self.assertEqual(e.workouts[0].duration_minutes, 30)


class EndpointTests(BaseTest):
    def make_exercise(self, name="Push-up"):
        return self.client.post("/exercises", json={"name": name, "category": "strength"})

    def make_workout(self):
        return self.client.post(
            "/workouts", json={"date": "2026-12-01", "duration_minutes": 40, "notes": "test"}
        )

    def test_create_and_list_exercises(self):
        self.assertEqual(self.make_exercise().status_code, 201)
        res = self.client.get("/exercises")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.get_json()), 1)

    def test_schema_rejects_bad_exercise(self):
        res = self.client.post("/exercises", json={"name": "X", "category": "party"})
        self.assertEqual(res.status_code, 400)

    def test_schema_rejects_bad_date(self):
        res = self.client.post("/workouts", json={"date": "not-a-date", "duration_minutes": 30})
        self.assertEqual(res.status_code, 400)

    def test_duplicate_exercise_returns_400(self):
        self.make_exercise()
        self.assertEqual(self.make_exercise().status_code, 400)

    def test_add_exercise_to_workout_and_view(self):
        ex_id = self.make_exercise().get_json()["id"]
        wo_id = self.make_workout().get_json()["id"]
        url = f"/workouts/{wo_id}/exercises/{ex_id}/workout_exercises"
        self.assertEqual(self.client.post(url, json={"reps": 10, "sets": 3}).status_code, 201)

        detail = self.client.get(f"/workouts/{wo_id}").get_json()
        self.assertEqual(detail["workout_exercises"][0]["reps"], 10)
        self.assertEqual(detail["workout_exercises"][0]["exercise"]["name"], "Push-up")

        ex_detail = self.client.get(f"/exercises/{ex_id}").get_json()
        self.assertEqual(ex_detail["workout_exercises"][0]["workout"]["id"], wo_id)

    def test_add_exercise_missing_measurement_rejected(self):
        ex_id = self.make_exercise().get_json()["id"]
        wo_id = self.make_workout().get_json()["id"]
        url = f"/workouts/{wo_id}/exercises/{ex_id}/workout_exercises"
        self.assertEqual(self.client.post(url, json={}).status_code, 400)

    def test_delete_workout_removes_join_rows(self):
        ex_id = self.make_exercise().get_json()["id"]
        wo_id = self.make_workout().get_json()["id"]
        self.client.post(
            f"/workouts/{wo_id}/exercises/{ex_id}/workout_exercises", json={"duration_seconds": 60}
        )
        self.assertEqual(self.client.delete(f"/workouts/{wo_id}").status_code, 204)
        self.assertEqual(WorkoutExercise.query.count(), 0)
        self.assertEqual(Exercise.query.count(), 1)  # the exercise itself survives

    def test_delete_exercise_removes_join_rows(self):
        ex_id = self.make_exercise().get_json()["id"]
        wo_id = self.make_workout().get_json()["id"]
        self.client.post(
            f"/workouts/{wo_id}/exercises/{ex_id}/workout_exercises", json={"duration_seconds": 60}
        )
        self.assertEqual(self.client.delete(f"/exercises/{ex_id}").status_code, 204)
        self.assertEqual(WorkoutExercise.query.count(), 0)

    def test_404s(self):
        self.assertEqual(self.client.get("/workouts/999").status_code, 404)
        self.assertEqual(self.client.get("/exercises/999").status_code, 404)
        self.assertEqual(self.client.delete("/workouts/999").status_code, 404)


if __name__ == "__main__":
    unittest.main()