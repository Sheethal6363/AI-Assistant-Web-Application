def test_homepage_status(client):
    """Test landing page loads with 200 OK."""
    response = client.get('/')
    assert response.status_code == 200
    assert b"Your Intelligent" in response.data or b"NexusAI" in response.data

def test_user_signup_success(client):
    """Test registering a new user."""
    payload = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123",
        "confirm_password": "password123"
    }
    res = client.post('/api/auth/signup', json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert data["success"] is True
    assert data["data"]["username"] == "testuser"

def test_user_signup_validation_mismatch(client):
    """Test password mismatch validation."""
    payload = {
        "username": "testuser2",
        "email": "test2@example.com",
        "password": "password123",
        "confirm_password": "differentpassword"
    }
    res = client.post('/api/auth/signup', json=payload)
    assert res.status_code == 400
    data = res.get_json()
    assert data["success"] is False
    assert "confirm_password" in data["errors"]

def test_user_login_success(client):
    """Test user signup followed by login."""
    # First signup
    client.post('/api/auth/signup', json={
        "username": "loginuser",
        "email": "login@example.com",
        "password": "securepassword",
        "confirm_password": "securepassword"
    })

    # Perform login
    res = client.post('/api/auth/login', json={
        "email": "login@example.com",
        "password": "securepassword"
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["data"]["username"] == "loginuser"

def test_user_login_invalid_credentials(client):
    """Test login with wrong password."""
    client.post('/api/auth/signup', json={
        "username": "wrongpassuser",
        "email": "wrong@example.com",
        "password": "correctpassword"
    })

    res = client.post('/api/auth/login', json={
        "email": "wrong@example.com",
        "password": "incorrectpassword"
    })
    assert res.status_code == 401
    data = res.get_json()
    assert data["success"] is False
