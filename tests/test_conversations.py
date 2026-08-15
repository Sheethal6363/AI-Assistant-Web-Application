def test_create_and_list_conversations(client):
    """Test creating a conversation and retrieving it in the history list."""
    res = client.post('/api/conversations', json={"title": "Python REST Discussion"})
    assert res.status_code == 201
    data = res.get_json()
    assert data["success"] is True
    conv_id = data["data"]["id"]

    # List conversations
    list_res = client.get('/api/conversations')
    assert list_res.status_code == 200
    list_data = list_res.get_json()
    assert any(c["id"] == conv_id for c in list_data["data"])

def test_rename_and_delete_conversation(client):
    """Test renaming a conversation and deleting it."""
    # Create conversation
    create_res = client.post('/api/conversations', json={"title": "Original Title"})
    conv_id = create_res.get_json()["data"]["id"]

    # Rename
    rename_res = client.put(f'/api/conversations/{conv_id}', json={"title": "Renamed Title"})
    assert rename_res.status_code == 200
    assert rename_res.get_json()["data"]["title"] == "Renamed Title"

    # Delete
    del_res = client.delete(f'/api/conversations/{conv_id}')
    assert del_res.status_code == 200
    assert del_res.get_json()["success"] is True

    # Verify deleted
    get_res = client.get(f'/api/conversations/{conv_id}')
    assert get_res.status_code == 404

def test_export_conversation(client):
    """Test exporting conversation to Markdown."""
    create_res = client.post('/api/conversations', json={"title": "Export Test Chat"})
    conv_id = create_res.get_json()["data"]["id"]

    export_res = client.get(f'/api/conversations/{conv_id}/export?format=md')
    assert export_res.status_code == 200
    assert b"# Export Test Chat" in export_res.data
