def test_chat_empty_message_validation(client):
    """Test sending empty message returns 400 error."""
    res = client.post('/api/chat', json={"message": "   "})
    assert res.status_code == 400
    data = res.get_json()
    assert data["success"] is False
    assert "Message cannot be empty" in data["message"]

def test_ai_health_diagnostic(client):
    """Test /api/ai/health diagnostic endpoint."""
    res = client.get('/api/ai/health')
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "configured" in data["data"]
    assert "active_provider" in data["data"]

def test_chat_missing_api_key_returns_explicit_error(client):
    """Test that missing API keys return explicit success: false without silent fake fallback."""
    res = client.post('/api/chat', json={"message": "Best places to visit in Karnataka?"})
    assert res.status_code == 400 or res.status_code == 500
    data = res.get_json()
    assert data["success"] is False
    assert "AI service unavailable" in data["message"] or "key" in data["message"].lower()

def test_gemini_provider_registration(app):
    """Test that GeminiProvider is correctly registered in AIService factory."""
    from backend.services.ai_service import AIService
    from backend.services.gemini_provider import GeminiProvider

    provider = AIService.get_provider("gemini", api_key="fake_test_key")
    assert isinstance(provider, GeminiProvider)
    assert provider.api_key == "fake_test_key"
