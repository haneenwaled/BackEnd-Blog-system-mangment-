def test_no_token_access(test_client):
    response = test_client.get("/users/")
    assert response.status_code == 401


def test_user_cannot_access_admin_route(test_client, user_token):
    response = test_client.delete(
        "/posts/1",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 403



'''def test_invalid_token(test_client):
    response = test_client.get(
        "/posts/",
        headers={"Authorization": "Bearer invalidtoken123"}
    )

    assert response.status_code == 401    
'''


'''def test_reader_cannot_delete_post(test_client, user_token):

    # create post
    post = test_client.post(
        "/posts/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"title": "x", "content": "y"}
    )

    post_id = post.json()["id"]

    # try delete
    response = test_client.delete(
        f"/posts/{post_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 403
'''
    


'''def test_admin_can_delete_post(test_client, admin_token):
    response = test_client.delete(
        "/posts/1",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code in [200, 204]    '''