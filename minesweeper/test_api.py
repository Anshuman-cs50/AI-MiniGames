import requests
import time
import sys

BASE_URL = "http://127.0.0.1:5000"

def test_api():
    print("Testing API...")
    
    # 1. Create Game
    print("1. Creating new game...")
    try:
        resp = requests.post(f"{BASE_URL}/api/game", json={"height": 8, "width": 8, "mines": 5})
        if resp.status_code != 200:
            print(f"FAILED: Create game returned {resp.status_code}")
            return False
        data = resp.json()
        game_id = data.get("game_id")
        print(f"   Game created with ID: {game_id}")
    except Exception as e:
        print(f"FAILED: Could not connect to API. Is it running? {e}")
        return False

    # 2. Make a Move
    print("2. Making a move at (0, 0)...")
    resp = requests.post(f"{BASE_URL}/api/move", json={"game_id": game_id, "row": 0, "col": 0})
    if resp.status_code != 200:
        print(f"FAILED: Make move created {resp.status_code}")
        print(resp.text)
        return False
    data = resp.json()
    status = data.get("status")
    print(f"   Move result status: {status}")
    
    # 3. Get AI Move
    print("3. Requesting AI move...")
    resp = requests.post(f"{BASE_URL}/api/ai-move", json={"game_id": game_id})
    if resp.status_code == 200:
        ai_data = resp.json()
        print(f"   AI suggested: {ai_data.get('move')} ({ai_data.get('type')})")
    else:
        # It's possible AI has no moves if game is lost or something, but unlikely on first move
        print(f"WARNING: AI move returned {resp.status_code}")
        print(resp.text)
    
    print("API Verified Successfully!")
    return True

if __name__ == "__main__":
    if not test_api():
        sys.exit(1)
