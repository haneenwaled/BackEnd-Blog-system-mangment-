def test_register(test_client):
    email = "unique@test.com"

    response = test_client.post("/auth/register", json={
        "username": "test",
        "email": email,
        "password": "123456"
    })

    assert response.status_code in [200, 201]

    

def test_login_success(test_client):
    response = test_client.post("/auth/login", json={
        "email": "test@test.com",
        "password": "123456"
    })

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(test_client):
    response = test_client.post("/auth/login", json={
        "email": "test@test.com",
        "password": "wrong"
    })

    assert response.status_code in [401, 404]


def test_duplicate_register(test_client):
    payload = {
        "username": "test_user",
        "email": "test@test.com",
        "password": "123456"
    }

    test_client.post("/auth/register", json=payload)
    response = test_client.post("/auth/register", json=payload)

    assert response.status_code == 400    



def test_register_missing_field(test_client):
    response = test_client.post("/auth/register", json={
        "username": "test",
        "email": "test2@test.com"
    })

    assert response.status_code == 422

