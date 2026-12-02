from fastapi import APIRouter, Depends, HTTPException

import models
from security import get_current_user
from datetime import timezone
import schemas 
from database import get_db
from clock import utc_now
from sqlalchemy.orm import Session

router = APIRouter()
def post_to_dict(db_post, now):
    expires_at = db_post.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    created_at = db_post.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    return {
        "id": db_post.id,
        "title": db_post.title,
        "body": db_post.body,
        "author_id": db_post.author_id,
        "created_at": created_at.isoformat(),
        "expires_at": expires_at.isoformat(),
        "topics": [topic.topic for topic in db_post.topics],
        "status": "Expired" if expires_at <= now else "Live"
    }
@router.post("", status_code=201)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    now = utc_now()
    if post.expires_at <= now:
        raise HTTPException(status_code=422, detail="expires_at must be in the future")


    db_post = models.Post(
        title=post.title,
        body=post.body,
        expires_at=post.expires_at,
        created_at=now,
        author_id=current_user.id
    )

    for topic in set(post.topics):
        db_post_topic = models.PostTopic(
             post=db_post,
             topic=topic
        )
        db.add(db_post_topic)

    db.add(db_post)
    db.commit()
    db.refresh(db_post) 

    return post_to_dict(db_post, now)
