from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3, max_length=100)
    description: str | None = Field(max_length=500, default=None)
    completed: bool | None = Field(default=None)


# Now:
# - str | None declares the accepted types.
# - Field(default=None) makes the field optional (not required).
# - Explicit None is accepted.

# Remember this formula
# Type annotation = What values are allowed?

# Default value = What happens when the field is omitted?

# Field constraints = What rules must the supplied value follow?


# Your next submission: Send me your corrected TaskUpdate class.

# You're learning an important distinction in Pydantic: nullable fields and non-required fields are not the same thing.


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(min_length=3, max_length=100, default=None)
    description: str | None = Field(max_length=500, default=None)
    completed: bool | None = Field(default=None)


TaskUpdate()
TaskUpdate(title="Python")
