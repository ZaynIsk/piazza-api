from pydantic import AwareDatetime, BaseModel, ConfigDict, EmailStr, field_validator, Field
from typing import Literal


# Registration payload.
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


# Login payload.
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Public user response.
class UserResponse(BaseModel):
    id: int
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


# Login token response.
class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class PostCreate(BaseModel):
    title: str
    body: str
    expires_at: AwareDatetime
    topics: list[Literal["Politics", "Health", "Sport", "Tech"]] = Field(min_length=1, max_length=4)
    @field_validator("title", "body")     
    @classmethod                     
    def not_blank(cls, value):      
        if not value.strip():         
            raise ValueError("must not be blank")   
        return value             


class ReactionCreate(BaseModel):
    value: Literal["like", "dislike"]


class CommentCreate(BaseModel):
    body: str

    @field_validator("body")
    @classmethod
    def not_blank(cls, value):
        if not value.strip():
            raise ValueError("must not be blank")
        return value
