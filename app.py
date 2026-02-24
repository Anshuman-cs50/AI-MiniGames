import uuid
import time
import copy
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

# Import game logic
# Assumes directories minesweeper, tictactoe, nim are in the same folder and have __init__.py
from minesweeper.minesweeper import Minesweeper, MinesweeperAI
from tictactoe import tictactoe
from nim.nim import Nim, NimAI, train

app = Flask(__name__)
CORS(app)

# --- GLOBAL STORE ---
games = {} # {game_id: session_data}

# --- NIM AI SETUP ---
print("Training Nim AI... this may take a few seconds.")
# Train with 10000 games to ensure competence
nim_ai = train(10000)
print("Nim AI training complete.")

# --- ROUTES ---

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/tictactoe")
def tictactoe_page():
    return render_template("tictactoe.html")

@app.route("/nim")
def nim_page():
    return render_template("nim.html")

@app.route("/minesweeper")
def minesweeper_page():
    return render_template("minesweeper.html")

# ==========================
# MINESWEEPER ENDPOINTS
# ==========================

@app.route("/api/minesweeper/game", methods=["POST"])
def minesweeper_new():
    data = request.get_json() or {}
    height = min(max(data.get("height", 8), 4), 16)
    width = min(max(data.get("width", 8), 4), 30)
    mines = min(max(data.get("mines", 8), 1), (height * width) - 1)

    game_id = str(uuid.uuid4())
    game = Minesweeper(height=height, width=width, mines=mines)
    ai = MinesweeperAI(height=height, width=width)

    games[game_id] = {
        "type": "minesweeper",
        "game": game,
        "ai": ai,
        "height": height,
        "width": width,
        "mines_count": mines,
        "over": False,
        "won": False,
        "revealed": set()
    }

    return jsonify({
        "game_id": game_id,
        "height": height,
        "width": width,
        "mines": mines
    })
 
@app.route("/api/minesweeper/move", methods=["POST"])
def minesweeper_move():
    data = request.get_json()
    game_id = data.get("game_id")
    row = data.get("row")
    col = data.get("col")

    if not game_id or game_id not in games or games[game_id]["type"] != "minesweeper":
        return jsonify({"error": "Invalid game ID"}), 404
    
    session = games[game_id]
    game = session["game"]
    ai = session["ai"]

    if session["over"]:
        return jsonify({"error": "Game is over"}), 400
    
    current_cell = (row, col)
    # Check bounds
    if not (0 <= row < game.height and 0 <= col < game.width):
        return jsonify({"error": "Out of bounds"}), 400

    # Reveal logic
    session["revealed"].add(current_cell)
    
    if game.is_mine(current_cell):
        session["over"] = True
        session["won"] = False
        return jsonify({"status": "lost", "board": get_minesweeper_board(session)})
    
    # Safe move logic
    nearby = game.nearby_mines(current_cell)
    ai.add_knowledge(current_cell, nearby)

    # Simple cascade for 0s
    if nearby == 0:
        queue = [current_cell]
        visited = set([current_cell])
        while queue:
            r, c = queue.pop(0)
            session["revealed"].add((r, c))
            count = game.nearby_mines((r, c))
            if (r, c) != current_cell:
                ai.add_knowledge((r, c), count)
            
            if count == 0:
                for i in range(r-1, r+2):
                    for j in range(c-1, c+2):
                        if 0 <= i < game.height and 0 <= j < game.width:
                            if (i, j) not in visited and (i, j) not in session["revealed"]:
                                visited.add((i, j))
                                queue.append((i, j))

    # Check win
    cells_total = game.height * game.width
    if len(session["revealed"]) == (cells_total - session["mines_count"]):
        session["over"] = True
        session["won"] = True
        return jsonify({"status": "won", "board": get_minesweeper_board(session)})

    return jsonify({"status": "playing", "board": get_minesweeper_board(session)})

@app.route("/api/minesweeper/ai-move", methods=["POST"])
def minesweeper_ai():
    data = request.get_json()
    game_id = data.get("game_id")
    if not game_id or game_id not in games: return jsonify({"error": "Invalid ID"}), 404
    
    session = games[game_id]
    if session["over"]: return jsonify({"error": "Game Over"}), 400
    
    ai = session["ai"]
    move = ai.make_safe_move()
    if move: return jsonify({"move": move, "type": "safe"})
    move = ai.make_random_move()
    if move: return jsonify({"move": move, "type": "random"})
    return jsonify({"error": "No moves"}), 400

def get_minesweeper_board(session):
    game = session["game"]
    revealed = session["revealed"]
    board = []
    for r in range(game.height):
        row = []
        for c in range(game.width):
            if (r, c) in revealed:
                if game.is_mine((r, c)): row.append("X")
                else: row.append(game.nearby_mines((r, c)))
            else: row.append(None)
        board.append(row)
    return board

# ==========================
# TICTACTOE ENDPOINTS
# ==========================

@app.route("/api/tictactoe/game", methods=["POST"])
def tictactoe_new():
    game_id = str(uuid.uuid4())
    # Board is list of lists
    board = tictactoe.initial_state()
    games[game_id] = {
        "type": "tictactoe",
        "board": board,
        "over": False,
        "winner": None
    }
    return jsonify({"game_id": game_id, "board": board, "turn": tictactoe.player(board)})

@app.route("/api/tictactoe/move", methods=["POST"])
def tictactoe_move():
    data = request.get_json()
    game_id = data.get("game_id")
    row = data.get("row")
    col = data.get("col") # 0-2

    if not game_id or game_id not in games or games[game_id]["type"] != "tictactoe":
        return jsonify({"error": "Invalid game"}), 404

    session = games[game_id]
    if session["over"]: return jsonify({"error": "Game over"}), 400
    
    board = session["board"]
    current_player = tictactoe.player(board)
    
    # Check validity
    if board[row][col] != tictactoe.EMPTY:
        return jsonify({"error": "Cell occupied"}), 400
    
    # Make move
    try:
        # result() returns new board, doesn't modify in place usually, but let's check tictactoe.py
        # tictactoe.result returns a deepcopy.
        new_board = tictactoe.result(board, (row, col))
        session["board"] = new_board
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    
    # Check if over
    if tictactoe.terminal(new_board):
        session["over"] = True
        w = tictactoe.winner(new_board) # Returns X, O, or None
        session["winner"] = w
        return jsonify({
            "status": "over", 
            "winner": w, 
            "board": new_board
        })
        
    return jsonify({
        "status": "playing",
        "board": new_board,
        "turn": tictactoe.player(new_board)
    })

@app.route("/api/tictactoe/ai-move", methods=["POST"])
def tictactoe_ai():
    data = request.get_json()
    game_id = data.get("game_id")
    session = games.get(game_id)
    if not session or session["type"] != "tictactoe": return jsonify({"error": "Invalid game"}), 404
    if session["over"]: return jsonify({"error": "Game over"}), 400
    
    board = session["board"]
    # Minimax returns a tuple (i, j)
    move = tictactoe.minimax(board)
    
    if move is None:
        # Should only happen if terminal
        return jsonify({"error": "No move possible"}), 400
        
    return jsonify({"move": move})

# ==========================
# NIM ENDPOINTS
# ==========================

@app.route("/api/nim/game", methods=["POST"])
def nim_new():
    data = request.get_json() or {}
    # Optionally customizable piles
    initial = data.get("piles", [1, 3, 5, 7])
    
    game_id = str(uuid.uuid4())
    game = Nim(initial=initial)
    
    games[game_id] = {
        "type": "nim",
        "game": game,
        "over": False,
        "winner": None
    }
    
    return jsonify({
        "game_id": game_id,
        "piles": game.piles,
        "turn": "human" # We assume human starts or we can toggle
    })

@app.route("/api/nim/move", methods=["POST"])
def nim_move():
    data = request.get_json()
    game_id = data.get("game_id")
    pile = data.get("pile")
    count = data.get("count")
    
    if not game_id or game_id not in games or games[game_id]["type"] != "nim":
        return jsonify({"error": "Invalid game"}), 404
        
    session = games[game_id]
    game = session["game"]
    
    if session["over"]: return jsonify({"error": "Game over"}), 400
    
    # Validate move
    if (pile, count) not in Nim.available_actions(game.piles):
        return jsonify({"error": "Invalid move"}), 400
        
    # Apply move
    game.move((pile, count))
    
    # Check winner
    if game.winner is not None:
        session["over"] = True
        # game.winner is 0 or 1. We map to Human/AI based on who moved?
        # In Nim class: 
        # self.player tracks *current* turn. 
        # If I just moved, self.player was updated to the *other* person.
        # But game.winner is set to self.player (the one who just emptied the pile).
        # So if I move and win, game.winner is ME.
        return jsonify({
            "status": "over",
            "piles": game.piles,
            "winner": "Human" if game.winner == 0 else "AI"
        })
    
    return jsonify({
        "status": "playing",
        "piles": game.piles,
        "turn": "ai"
    })

@app.route("/api/nim/ai-move", methods=["POST"])
def nim_ai_move():
    data = request.get_json()
    game_id = data.get("game_id")
    session = games.get(game_id)
    if not session or session["type"] != "nim": return jsonify({"error": "Invalid game"}), 404
    
    game = session["game"]
    if session["over"]: return jsonify({"error": "Game over"}), 400
    
    # AI chooses action
    # epsilon=False means greedy (best) move
    pile, count = nim_ai.choose_action(game.piles, epsilon=False)
    
    # Apply AI move logic to game state
    game.move((pile, count))
    
    response = {
        "move": {"pile": pile, "count": count},
        "piles": game.piles
    }
    
    if game.winner is not None:
        session["over"] = True
        response["status"] = "over"
        response["winner"] = "Human" if game.winner == 0 else "AI"
    else:
        response["status"] = "playing"
        response["turn"] = "human"
        
    return jsonify(response)


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
