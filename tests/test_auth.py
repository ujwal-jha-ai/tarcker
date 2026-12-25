def test_navbar_logged_out(client):
    """Test that the navbar shows logged-out links when user is not authenticated."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Sign in" in response.data
    assert b"Create account" in response.data
    assert b"Dashboard" not in response.data
    assert b"Logout" not in response.data


def test_navbar_logged_in(client):
    """Test that the navbar shows logged-in links when user is authenticated."""
    # Register and automatically log in
    client.post("/register", data={
        "name": "Test User",
        "email": "navbar@example.com",
        "password": "password123"
    }, follow_redirects=True)

    response = client.get("/")
    assert response.status_code == 200
    assert b"Dashboard" in response.data
    assert b"Logout" in response.data
    assert b"Create account" not in response.data


def test_register_preserves_data_on_error(client):
    """Test that registration form preserves entered name/email on error."""
    # First, register a user
    client.post("/register", data={
        "name": "First User",
        "email": "duplicate@example.com",
        "password": "password123"
    })

    # Try to register again with the same email
    response = client.post("/register", data={
        "name": "Second User",
        "email": "duplicate@example.com",
        "password": "password123"
    })

    assert response.status_code == 200
    assert b"An account with that email already exists." in response.data
    # Check that the form kept the entered name and email
    assert b'value="Second User"' in response.data
    assert b'value="duplicate@example.com"' in response.data


def test_login_preserves_email_on_error(client):
    """Test that login form preserves entered email on invalid credentials."""
    response = client.post("/login", data={
        "email": "wrong@example.com",
        "password": "wrongpassword"
    })

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data
    assert b'value="wrong@example.com"' in response.data


def test_successful_registration_and_login_flow(client):
    """Test full registration, login, and logout sequence."""
    # 1. Register
    response = client.post("/register", data={
        "name": "Jane Doe",
        "email": "jane@example.com",
        "password": "password123"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Account created" in response.data
    assert b"Jane Doe" in response.data

    # 2. Logout
    response = client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"signed out" in response.data.lower()

    # 3. Login
    response = client.post("/login", data={
        "email": "jane@example.com",
        "password": "password123"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Welcome back, Jane Doe!" in response.data
