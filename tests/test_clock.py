from datetime import datetime, timedelta, timezone

PASSWORD = "secret123"

def test_post_expires_when_clock_moves(client, clock):
    # Register a user and log in
    user = {"email": "test@example.com", "password": PASSWORD}
    response = client.post("/auth/register", json=user)
    assert response.status_code == 201

    response = client.post("/auth/login", json={"email": user["email"], "password": user["password"]})
    assert response.status_code == 200
    token = response.json()["access_token"]

    # Create a post
    post_data = {"title": "Test Post", "body": "expires_at test", "expires_at": (clock.now() + timedelta(minutes=30)).isoformat(), "topics": ["Tech"]}
    response = client.post("/posts", json=post_data, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    assert response.json()["status"] == "Live"
    post_id = response.json()["id"]

    # Advance the clock
    clock.advance(seconds=3600)  # Advance by 1 hour

    # Check if the post has expired
    response = client.get(f"/posts/{post_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["status"] == "Expired"


