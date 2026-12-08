from datetime import datetime, timedelta, timezone

from tests.conftest import client, clock

PASSWORD = "secret123"

def login_as(client, email):
    client.post("/auth/register", json={"email": email, "password": PASSWORD})
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}



def make_post (client, headers, clock, title, topic, minutes):
    expires = (clock.now() + timedelta(minutes=minutes)).isoformat()
    response = client.post(
            "/posts", json={"title": title, "body": "expires_at test", "expires_at": expires, "topics": [topic]},
              headers=headers
        )
    assert response.status_code == 201
    return response.json()

def setup_tech_posts(client, clock):
    olga = login_as(client, "olga@test.com")
    nick = login_as(client, "nick@test.com")
    mary = login_as(client, "mary@test.com")
    nestor = login_as(client, "nestor@test.com")
    olga_test = make_post(client, olga, clock, "Olga's Tech Post", "Tech", 120)
    nick_test = make_post(client, nick, clock, "Nick's Tech Post", "Tech", 120)
    mary_test = make_post(client, mary, clock, "Mary's Tech Post", "Tech", 120)
    return olga, nick, mary, nestor,  olga_test, nick_test, mary_test



USERS = [
    "olga@test.com", "nick@test.com", "mary@test.com", "nestor@test.com"
]

def test_TC01_to_TC03(client):
    # Register and log in as a user
    for email in USERS:
        response = client.post("/auth/register", json={"email": email, "password": PASSWORD})
        assert response.status_code == 201

    for email in USERS:
        response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
        assert response.status_code == 200
        assert "access_token" in response.json()

    response = client.get("/posts")
    assert response.status_code == 401




def test_tc04_to_tc06_tech_posts(client, clock):
    olga = login_as(client, "olga@test.com")
    nick = login_as(client, "nick@test.com")
    mary = login_as(client, "mary@test.com")
    olga_test = make_post(client, olga, clock, "Olga's Tech Post", "Tech", 120)
    nick_test = make_post(client, nick, clock, "Nick's Tech Post", "Tech", 120)
    mary_test = make_post(client, mary, clock, "Mary's Tech Post", "Tech", 120)



