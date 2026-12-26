from test_scenarios import login_as, make_post

def test_missing_post(client):
    headers = login_as(client, "missing@test.com")

  
    response = client.get("/posts/999", headers=headers)
    assert response.status_code == 404

    response = client.put(
        "/posts/999/reaction",
        json={"value": "like"},
        headers=headers
    )
    assert response.status_code == 404
      
    response = client.post(
        "/posts/999/comments",
        json={"body": "This post does not exist"},
        headers=headers
    )
    assert response.status_code == 404
    



def test_empty_ranking(client):
    headers = login_as(client, "ranking@test.com")

    response = client.get(
        "/topics/Politics/most-active",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_repeated_reaction(client, clock):
    reader = login_as(client, "author@test.com")
    author = login_as(client, "reader@test.com")
    
    post = make_post(
        client, author, clock,
        "Repeated Like Test", "Tech", 60
    )

    response = client.put(
        f"/posts/{post['id']}/reaction",
        json={"value": "like"},
        headers=reader
    )
    assert response.status_code == 200

    response = client.put(
        f"/posts/{post['id']}/reaction",
        json={"value": "like"},
        headers=reader
    )
    assert response.status_code == 200

    response = client.get(
        f"/posts/{post['id']}",
        headers=reader
    )
    assert response.status_code == 200
    assert response.json()["likes"] == 1
    assert response.json()["dislikes"] == 0


def test_switched_reaction(client, clock):
    reader = login_as(client, "author@test.com")
    author = login_as(client, "reader@test.com")
    
    post = make_post(
        client, author, clock,
        "Repeated Like Test", "Tech", 60
    )

    response = client.put(
        f"/posts/{post['id']}/reaction",
        json={"value": "like"},
        headers=reader
    )
    assert response.status_code == 200

    response = client.put(
        f"/posts/{post['id']}/reaction",
        json={"value": "dislike"},
        headers=reader
    )
    assert response.status_code == 200

    response = client.get(
        f"/posts/{post['id']}",
        headers=reader
    )
    assert response.status_code == 200
    assert response.json()["likes"] == 0
    assert response.json()["dislikes"] == 1



def test_empty_comment(client, clock):
    reader = login_as(client, "reader@test.com")
    author = login_as(client, "author@test.com")

    post = make_post(
        client, author, clock,
        "Empty Comment Test", "Tech", 60
    )

    response = client.post(
        f"/posts/{post['id']}/comments",
        json={"body": "   "},
        headers=reader
    )
    assert response.status_code == 422

    response = client.get(
        f"/posts/{post['id']}",
        headers=reader
    )
    assert response.status_code == 200
    assert response.json()["comments"] == []

def test_comment_after_expiry(client, clock):
    clock.advance(minutes=15)
    response = client.put(f"/posts/{nestor_health_post['id']}/reaction", json={"value": "like"}, headers=mary)
    assert response.status_code == 409
    response = client.post(f"/posts/{nestor_health_post['id']}/comments", json={"body": "Great health post!"}, headers=mary)
assert response.status_code == 209