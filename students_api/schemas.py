from pydantic import BaseModel, ConfigDict, Field, field_validator


class StudentCreate(BaseModel):
    first_name: str = Field(min_length=2, max_length=50)
    last_name: str = Field(min_length=2, max_length=50)
    email: str = Field(min_length=5, max_length=100)
    age: int = Field(ge=16, le=100)
    gpa: float = Field(ge=0.0, le=4.0)

    @field_validator("first_name", "last_name", mode="before")
    @classmethod
    def clean_name(cls, value):
        if isinstance(value, str):
            return value.strip().capitalize()
        return value

    @field_validator("email", mode="before")
    @classmethod
    def clean_email(cls, value):
        if not isinstance(value, str):
            return value
        value = value.strip().lower()
        if "@" not in value:
            raise ValueError("email-ში აუცილებლად უნდა იყოს @")
        local, _, domain = value.partition("@")
        if not local or "." not in domain or domain.startswith(".") or domain.endswith("."):
            raise ValueError("email-ის ფორმატი არასწორია: @-ის შემდეგ წერტილი და დომენი უნდა იყოს")
        return value


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: str
    age: int
    gpa: float
