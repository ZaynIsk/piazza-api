from fastapi import APIRouter, Depends, HTTPException
from typing import Literal
import models
from security import get_current_user
from datetime import timezone
import schemas 
from database import get_db
from clock import utc_now
from sqlalchemy.orm import Session

router = APIRouter()

def post_to_dict(db_post, now):
    # Normalize stored timestamps.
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
        "status": "Expired" if expires_at <= now else "Live",
        "likes": sum(1 for reaction in db_post.reactions if reaction.reaction_type == "like"),
        "dislikes": sum(1 for reaction in db_post.reactions if reaction.reaction_type == "dislike"),
        "comments": [{"id": comment.id, "user_id": comment.user_id, "body": comment.body, "created_at": comment.created_at.isoformat()} for comment in db_post.comments]
    }
@router.post("", status_code=201)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    now = utc_now()
    # Do not create already-expired posts.
    if post.expires_at <= now:
        raise HTTPException(status_code=422, detail="expires_at must be in the future")


    db_post = models.Post(
        title=post.title,
        body=post.body,
        expires_at=post.expires_at.astimezone(timezone.utc),
        created_at=now,
        author_id=current_user.id
    )

    # Store each topic once.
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

#Get function for data on a post 
@router.get("/{post_id}")
def get_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    now = utc_now()
    return post_to_dict(db_post, now)    

@router.get("")
#Gets a post with topic(s) and status 
def get_posts(topic: Literal["Politics", "Health", "Sport", "Tech"] | None = None, status: Literal["Live", "Expired"] | None = None, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    now = utc_now()
    db_posts = db.query(models.Post)

    if topic is not None:
        db_posts = db_posts.join(models.PostTopic).filter(models.PostTopic.topic == topic)

    if status is not None:
        if status == "Live":
            db_posts = db_posts.filter(models.Post.expires_at > now)
        elif status == "Expired":
            db_posts = db_posts.filter(models.Post.expires_at <= now)

    return [post_to_dict(db_post, now) for db_post in db_posts] 

#A reaction function for reactions (Likes and Dislikes)
@router.put("/{post_id}/reaction")
def react_to_post(post_id: int, reaction: schemas.ReactionCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    now = utc_now()
    expires_at = db_post.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= now:
        raise HTTPException(status_code=409, detail="Post is expired, cannot react")
    if db_post.author_id == current_user.id:
        raise HTTPException(status_code=403, detail="Cannot react to your own post")
    

    existing_reaction = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.user_id == current_user.id).first()

    if existing_reaction is not None:
        existing_reaction.reaction_type = reaction.value
    else:
        new_reaction = models.Reaction(
            post_id=post_id,
            user_id=current_user.id,
            reaction_type=reaction.value
        )
        db.add(new_reaction)

    db.commit()
    db.refresh(db_post)
    return post_to_dict(db_post, now)

#A post function for comments saving daya of new comments 
@router.post("/{post_id}/comments", status_code=201)
def add_comment_to_post(post_id: int, comment: schemas.CommentCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    now = utc_now()
    expires_at = db_post.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= now:
        raise HTTPException(status_code=409, detail="Post is expired, cannot add comment")
    
    new_comment = models.Comment(
        post_id=post_id,
        user_id=current_user.id,
        body=comment.body,
        created_at=now
    )
    db.add(new_comment)

    db.commit()
    db.refresh(new_comment)
    return {
        "id": new_comment.id,
        "post_id": new_comment.post_id,
        "user_id": new_comment.user_id,
        "body": new_comment.body,
        "created_at": new_comment.created_at.isoformat()
    }      
          