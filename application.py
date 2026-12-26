from fastapi import FastAPI

import models
from database import engine
from routers import auth, profile, posts, topics


def create_app(db_engine=engine):
    # Initialize tables before serving requests.
    models.Base.metadata.create_all(bind=db_engine)
    app = FastAPI()

    # Mount feature routes.
    app.include_router(auth.router, prefix="/auth")
    app.include_router(profile.router, prefix="/profile")
    app.include_router(posts.router, prefix="/posts")
    app.include_router(topics.router, prefix="/topics")
    @app.get("/")
    def home():
        return {"message": "Piazza v2 is running"}

    @app.get("/health")
    def health():
        return {"message": "Piazza is healthy"}
    
    return app