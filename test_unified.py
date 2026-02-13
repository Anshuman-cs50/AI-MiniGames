import requests
import time
import sys

BASE_URL = "http://127.0.0.1:5000"

def test_unified():
    print("Testing Unified API...")
    
    # 1. MINESWEEPER
    print("\n--- Testing Minesweeper ---")
    resp = requests.post(f"{BASE_URL}/api/minesweeper/game", json={"height": 5, "width": 5})
    if resp.status_code == 200:
        ms_id = resp.json().get("game_id")
        print(f"Minesweeper Game ID: {ms_id}")
        resp = requests.post(f"{BASE_URL}/api/minesweeper/move", json={"game_id": ms_id, "row": 0, "col": 0})
        print(f"MoveStatus: {resp.json().get('status')}")
    else:
        print("FAILED Minesweeper")
        return False

    # 2. TIC TAC TOE
    print("\n--- Testing Tic-Tac-Toe ---")
    resp = requests.post(f"{BASE_URL}/api/tictactoe/game")
    if resp.status_code == 200:
        ttt_id = resp.json().get("game_id")
        print(f"TTT Game ID: {ttt_id}")
        # AI Move check
        resp = requests.post(f"{BASE_URL}/api/tictactoe/ai-move", json={"game_id": ttt_id})
        print(f"AI Move: {resp.json().get('move')}")
    else:
        print("FAILED Tic-Tac-Toe")
        return False

    # 3. NIM
    print("\n--- Testing Nim ---")
    resp = requests.post(f"{BASE_URL}/api/nim/game")
    if resp.status_code == 200:
        nim_id = resp.json().get("game_id")
        print(f"Nim Game ID: {nim_id}")
        # Make a move
        resp = requests.post(f"{BASE_URL}/api/nim/move", json={"game_id": nim_id, "pile": 0, "count": 1})
        print(f"MoveStatus: {resp.json().get('status')}")
        # AI move
        resp = requests.post(f"{BASE_URL}/api/nim/ai-move", json={"game_id": nim_id})
        print(f"AI Move: {resp.json().get('move')}")
    else:
        print("FAILED Nim")
        return False
        
    print("\nALL SYSTEMS GO!")
    return True

if __name__ == "__main__":
    if not test_unified():
        sys.exit(1)
