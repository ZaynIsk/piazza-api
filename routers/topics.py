from fastapi import APIRouter, Depends, HTTPException
from typing import Literal

from httpx import post
import models
from security import get_current_user
from datetime import timezone
import schemas 
from database import get_db
from clock import utc_now
from sqlalchemy.orm import Session
from routers.posts import post_to_dict 

router = APIRouter()


#Function for most- active posts based on topic and status (Live or Expired)
@router.get("/{topic}/most-active")
def get_most_active_posts(topic: Literal["Politics", "Sport", "Health", "Tech"], db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    now = utc_now()
    posts = db.query(models.Post).join(models.PostTopic).filter(models.PostTopic.topic == topic).all()
    dicts = [post_to_dict(post, now) for post in posts]
    keep = [post for post in dicts if post["status"] == "Live"]
    if not keep:
        return []
    best = max(keep, key=lambda post: (post["likes"] + post["dislikes"], post["created_at"], -post["id"]))
    return [best]

