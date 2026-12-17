from marshmallow import Schema, ValidationError, fields, validate, validates_schema

from models import ALLOWED_CATEGORIES


class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)  # dump_only = output only, never accepted as input
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    category = fields.Str(required=True, validate=validate.OneOf(ALLOWED_CATEGORIES))
    equipment_needed = fields.Bool(load_default=False)


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1, max=600))
    notes = fields.Str(allow_none=True, validate=validate.Length(max=500))


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(allow_none=True, validate=validate.Range(min=1, max=1000))
    sets = fields.Int(allow_none=True, validate=validate.Range(min=1, max=100))
    duration_seconds = fields.Int(allow_none=True, validate=validate.Range(min=1, max=36000))
    exercise = fields.Nested(ExerciseSchema, dump_only=True)

    @validates_schema
    def require_measurement(self, data, **kwargs):
        has_reps_sets = data.get("reps") is not None and data.get("sets") is not None
        has_duration = data.get("duration_seconds") is not None
        if not (has_reps_sets or has_duration):
            raise ValidationError(
                "Provide both reps and sets, or a duration_seconds value.",
                field_name="_schema",
            )


class WorkoutExerciseForWorkoutSchema(Schema):
    id = fields.Int()
    reps = fields.Int()
    sets = fields.Int()
    duration_seconds = fields.Int()
    exercise = fields.Nested(ExerciseSchema)


class WorkoutDetailSchema(WorkoutSchema):
    workout_exercises = fields.Nested(WorkoutExerciseForWorkoutSchema, many=True)


class WorkoutExerciseForExerciseSchema(Schema):
    id = fields.Int()
    reps = fields.Int()
    sets = fields.Int()
    duration_seconds = fields.Int()
    workout = fields.Nested(WorkoutSchema)


class ExerciseDetailSchema(ExerciseSchema):
    workout_exercises = fields.Nested(WorkoutExerciseForExerciseSchema, many=True)