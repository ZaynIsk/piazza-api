from datetime import datetime, timedelta, timezone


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
    # #TC01: Register and login multiple users
    for email in USERS:
        response = client.post("/auth/register", json={"email": email, "password": PASSWORD})
        assert response.status_code == 201
#TC02: Login with correct credentials
    for email in USERS:
        response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
        assert response.status_code == 200
        assert "access_token" in response.json()
#TC03: Olga request without token is rejected
    response = client.get("/posts")
    assert response.status_code == 401




def test_tc04_to_tc06_tech_posts(client, clock):
    olga = login_as(client, "olga@test.com")
    nick = login_as(client, "nick@test.com")
    mary = login_as(client, "mary@test.com")
    olga_test = make_post(client, olga, clock, "Olga's Tech Post", "Tech", 120)
    nick_test = make_post(client, nick, clock, "Nick's Tech Post", "Tech", 120)
    mary_test = make_post(client, mary, clock, "Mary's Tech Post", "Tech", 120)


def test_tc07_to_tc13(client, clock):
    olga, nick, mary, nestor, olga_test, nick_test, mary_test = setup_tech_posts(client, clock)
    # Tech browsing returns 3 posts with no initial reactions
    response = client.get("posts?topic=Tech", headers=olga)
    assert response.status_code == 200
    assert len(response.json()) == 3

    #TC08: Nick and Olga like Mary's post
    response = client.put(f"/posts/{mary_test['id']}/reaction", json={"value": "like"}, headers=nick)
    assert response.status_code == 200
    response = client.put(f"/posts/{mary_test['id']}/reaction", json={"value": "like"}, headers=olga)
    assert response.status_code == 200

     #TC09: Nestore likes Nick's post and dislikes Mary's post
    response = client.put(f"/posts/{nick_test['id']}/reaction", json={"value": "like"}, headers=nestor)
    assert response.status_code == 200
    response = client.put(f"/posts/{mary_test['id']}/reaction", json={"value": "dislike"}, headers=nestor)
    assert response.status_code == 200

    #TC010: Counts show Mary with two likes and one dislike, and Nick wiht one like
    response = client.get(f"/posts/{mary_test['id']}", headers=olga)
    assert response.status_code == 200
    assert response.json()["likes"] == 2
    assert response.json()["dislikes"] == 1
    response = client.get(f"/posts/{nick_test['id']}", headers=olga)
    assert response.status_code == 200
    assert response.json()["likes"] == 1

    #TC011: Mary's attempt to like her own post is rejected
    response = client.put(f"/posts/{mary_test['id']}/reaction", json={"value": "like"}, headers=mary)
    assert response.status_code == 403 

    #TC012: Nick and Olga each add atleast two comments to Mary's post
    response = client.post(f"/posts/{mary_test['id']}/comments", json={"body": "Great post!"}, headers=nick)
    assert response.status_code == 201
    response = client.post(f"/posts/{mary_test['id']}/comments", json={"body": "I agree!"}, headers=nick)
    assert response.status_code == 201
    response = client.post(f"/posts/{mary_test['id']}/comments", json={"body": "Thanks for sharing!"}, headers=olga)
    assert response.status_code == 201
    response = client.post(f"/posts/{mary_test['id']}/comments", json={"body": "Interesting perspective!"}, headers=olga)
    assert response.status_code == 201

    #TC013: Browsing returns the correct reaction counts and comments
    response = client.get(f"/posts/{mary_test['id']}", headers=olga)
    assert response.status_code == 200
    assert response.json()["likes"] == 2
    assert response.json()["dislikes"] == 1
    assert len(response.json()["comments"]) == 4


def test_tc14_to_tc20(client, clock):
    olga, nick, mary, nestor, olga_test, nick_test, mary_test = setup_tech_posts(client, clock)

    # Set up reactions required for TC20.
    client.put(f"/posts/{mary_test['id']}/reaction", json={"value": "like"}, headers=nick)
    client.put(f"/posts/{mary_test['id']}/reaction", json={"value": "like"}, headers=olga)
    client.put(f"/posts/{nick_test['id']}/reaction", json={"value": "like"}, headers=nestor)
    client.put(f"/posts/{mary_test['id']}/reaction", json={"value": "dislike"}, headers=nestor)

    #TC014: Nestor creates a Health post
    nestor_health_post = make_post(client, nestor, clock, "Nestor's Health Post", "Health", 10)
    assert nestor_health_post["status"] == "Live"

    #TC015:Health browising returns the appr. health post
    response = client.get("/posts?topic=Health", headers=olga)
    assert response.json()[0]["id"] == nestor_health_post["id"]
    assert response.status_code == 200
    assert len(response.json()) == 1

    #TC016: Mary comments on Nestor's Live Health post
    response = client.post(f"/posts/{nestor_health_post['id']}/comments", json={"body": "Great health post!"}, headers=mary)
    assert response.status_code == 201

    #TC017: Mary's attempted reaction after its expiry is rejected 
    clock.advance(minutes=15)  
    response = client.put(f"/posts/{nestor_health_post['id']}/reaction", json={"value": "like"}, headers=mary)
    assert response.status_code == 409

    #TC018: The expired Health post remains readable with its existing comment
    response = client.get(f"/posts/{nestor_health_post['id']}", headers=olga)
    assert response.status_code == 200
    assert len(response.json()["comments"]) == 1
    assert response.json()["status"] == "Expired"

    #TC019:Expired-post browsing for Sport teruns an empty list when none exist
    response = client.get("/posts?topic=Sport&status=Expired", headers=olga)
    assert response.status_code == 200
    assert response.json() == []

    #TC020: Mary's post is the most-active Tech post while the relevant Tech posts remain live
    response = client.get("/topics/Tech/most-active", headers=olga)
    assert response.status_code == 200
    assert response.json()[0]["id"] == mary_test["id"]


