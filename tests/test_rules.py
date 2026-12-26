from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from routers.posts import post_to_dict

EXPIRY = datetime(2027, 1, 1, 12, 0, tzinfo=timezone.utc)
                  


def make_fake_post(reactions=()):
    return SimpleNamespace(
        id=1,
        title="Test",
        body="Body",
        author_id=1,
        created_at=EXPIRY - timedelta(hours=1),
        expires_at=EXPIRY,                                 
        topics=[SimpleNamespace(topic="Tech")],            
        reactions=[SimpleNamespace(reaction_type=r) for r in reactions],
        comments=[],                                   
    )

def test_post_is_live_before_expiry():
    result = post_to_dict(make_fake_post(), EXPIRY - timedelta(seconds=1))
    assert result["status"] == "Live"


def test_post_is_live_at_exactly_expiry():
    result = post_to_dict(make_fake_post(), EXPIRY )
    assert result["status"] == "Expired"

def test_post_is_expired_after_expiry():
    result = post_to_dict(make_fake_post(), EXPIRY + timedelta(seconds=1))
    assert result["status"] == "Expired"

def test_reaction_counts():
    result = post_to_dict(make_fake_post(reactions=["like", "like", "dislike"]), EXPIRY - timedelta(seconds=100))
    assert result["likes"] == 2
    assert result["dislikes"] == 1

