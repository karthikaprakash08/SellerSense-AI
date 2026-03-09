"""Quick test for copilot chat endpoint."""
import httpx

def test_chat():
    # Login
    r = httpx.post("http://localhost:8000/auth/login", json={"email": "seller@example.com", "password": "password123"})
    assert r.status_code == 200, f"Login failed: {r.text}"
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Test provider
    r2 = httpx.get("http://localhost:8000/copilot/provider", headers=headers)
    print("Provider:", r2.status_code, r2.json())

    # Test chat
    r3 = httpx.post("http://localhost:8000/copilot/chat", json={"message": "hello"}, headers=headers, timeout=30)
    print("Chat status:", r3.status_code)
    if r3.status_code == 200:
        data = r3.json()
        print("Intent:", data.get("intent"))
        print("Reply:", data.get("reply")[:500])
    else:
        print("Error body:", r3.text[:1000])

if __name__ == "__main__":
    test_chat()
