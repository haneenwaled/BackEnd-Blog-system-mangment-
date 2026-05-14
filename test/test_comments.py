"""def test_add_comment(test_client, user_token):
    # 1️⃣ create post first
    post_res = test_client.post(
        "/posts/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"title": "test", "content": "test content"}
    )

    post_id = post_res.json()["id"]

    # 2️⃣ now comment on real post
    response = test_client.post(
        f"/comments/posts/{post_id}/comments",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"content": "nice post"}
    )

    assert response.status_code in [200, 201]

"""



def test_get_comments(test_client):
    response = test_client.get("/comments/posts/1")
    assert response.status_code == 200


def test_invalid_post_comment(test_client, user_token):
    response = test_client.post(
        "/comments/posts/9999/comments",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"content": "test"}
    )

    assert response.status_code in [404, 400]



def test_comment_nonexistent_post(test_client, user_token):
    response = test_client.post(
        "/comments/posts/9999/comments",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"content": "test"}
    )

    assert response.status_code == 404    