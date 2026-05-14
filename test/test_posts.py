def test_create_post(test_client, admin_token):
    response = test_client.post(
        "/posts/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "title": "Test Post",
            "content": "Hello world"
        }
    )

    assert response.status_code in [200, 201]


def test_get_posts(test_client):
    response = test_client.get("/posts/")
    assert response.status_code == 200


def test_create_post_missing_title(test_client, admin_token):
    response = test_client.post(
        "/posts/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"content": "hello"}
    )

    assert response.status_code == 422    