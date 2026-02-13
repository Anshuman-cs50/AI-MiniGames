import uuid
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from minesweeper import Minesweeper, MinesweeperAI

app = Flask(__name__)
CORS(app)

# In-memory storage for active games
games = {}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/game", methods=["POST"])
def new_game():
    """
    Start a new game.
    Optional JSON body can specify:
    - height (default 8)
    - width (default 8)
    - mines (default 8)
    """
    data = request.get_json() or {}
    height = data.get("height", 8)
    width = data.get("width", 8)
    mines = data.get("mines", 8)
    
    # Cap dimensions to avoid abuse
    height = min(max(height, 4), 16)
    width = min(max(width, 4), 30)
    mines = min(max(mines, 1), (height * width) - 1)

    game_id = str(uuid.uuid4())
    game = Minesweeper(height=height, width=width, mines=mines)
    ai = MinesweeperAI(height=height, width=width)

    games[game_id] = {
        "game": game,
        "ai": ai,
        "id": game_id,
        "height": height,
        "width": width,
        "mines_count": mines,
        "over": False,
        "won": False
    }

    return jsonify({
        "game_id": game_id,
        "height": height,
        "width": width,
        "mines": mines
    })

@app.route("/api/move", methods=["POST"])
def make_move():
    """
    Make a move on the board.
    JSON body must include:
    - game_id
    - row
    - col
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    game_id = data.get("game_id")
    row = data.get("row")
    col = data.get("col")

    if not game_id or game_id not in games:
        return jsonify({"error": "Invalid game ID"}), 404

    session = games[game_id]
    game = session["game"]
    ai = session["ai"]

    if session["over"]:
        return jsonify({"error": "Game is already over"}), 400
    
    # Check bounds
    if not (0 <= row < game.height and 0 <= col < game.width):
        return jsonify({"error": "Move out of bounds"}), 400

    # If already revealed, do nothing (or return error)
    # The game logic doesn't explicitly prevent clicking revealed, but let's check
    # We don't have direct access to 'revealed' set in Minesweeper class, 
    # but we can check if it's a known move in AI or if it's a mine.
    # Actually, Minesweeper class doesn't track 'revealed' publically easily other than printing.
    # Wait, looking at Minesweeper class: 
    # self.board is the truth (minemap). 
    # self.mines_found is for flags.
    # It seems the original runner.py tracked made moves separately or relied on UI.
    # We need to track the state of the board (masked/revealed) in our session wrapper 
    # or rely on the AI's moves_made? 
    # Let's add a 'revealed' set to our session object to track what the user sees.
    
    if "revealed" not in session:
        session["revealed"] = set()
    
    current_cell = (row, col)

    # If hit mine
    if game.is_mine(current_cell):
        session["over"] = True
        session["won"] = False
        return jsonify({
            "status": "lost",
            "board": get_board_state(session)
        })
    
    # If safe, reveal it and add to AI knowledge
    # We need to know the count of nearby mines to invoke AI inference properly
    nearby_mines = game.nearby_mines(current_cell)
    
    # Update AI
    ai.add_knowledge(current_cell, nearby_mines)
    
    # We also need to reveal this cell for the player
    session["revealed"].add(current_cell)
    
    # Auto-reveal safe moves logic? 
    # The original game doesn't auto-cascade on 0, but it's a common feature. 
    # CS50 implementation: AI infers safe moves. 
    # For this API, let's just reveal the clicked cell. 
    # If users want cascade, they can implement it or we can add it later.
    # Wait, the AI `add_knowledge` might infer other safe cells, but it doesn't "click" them.
    # However, if the user hits a 0, standard minesweeper reveals neighbors. 
    # The `Minesweeper` class doesn't allow recursive reveal. 
    # We will stick to single click for now to match the strict logic, 
    # OR we can implement strict 0-cascade if the user wants a playable game.
    # Let's add simple BFS zero-cascade for better playability.
    
    if nearby_mines == 0:
        # BFS to reveal all connected zeros and their neighbors
        queue = [current_cell]
        visited = set([current_cell])
        while queue:
            r, c = queue.pop(0)
            session["revealed"].add((r, c))
            # Add knowledge to AI for auto-revealed cells too? 
            # Yes, otherwise AI state desyncs.
            # However, `ai.add_knowledge` is expensive. 
            # Doing it for many cells might slow it down. 
            # BUT, the AI needs to know they are safe.
            # Let's only call ai.add_knowledge if we actually process the move.
            # To avoid complexity in this first pass, let's NOT add cascade yet 
            # unless the user asks for it. 
            # Actually, without cascade, the game is very tedious.
            # I'll implement a safe cascade for 0s.
            
            # Re-fetching nearby because we are iterating
            count = game.nearby_mines((r, c))
            if (r, c) != current_cell: # We already added the first one
                ai.add_knowledge((r, c), count)
            
            if count == 0:
                for i in range(r - 1, r + 2):
                    for j in range(c - 1, c + 2):
                        if 0 <= i < game.height and 0 <= j < game.width:
                            if (i, j) not in visited and (i, j) not in session["revealed"]:
                                visited.add((i, j))
                                queue.append((i, j))
    
    # Check win condition
    # Win if (total cells - mines) == revealed cells
    # OR if all mines are flagged (but we aren't tracking flags strictly for win, usually it's revealed safes)
    # The Minesweeper.won() checks if mines_found == mines. 
    # mines_found tracks flags in the original class? 
    # No, Minesweeper.mines_found is a set. 
    # But usually Minesweeper is won when all non-mines are revealed.
    # Let's check both or just the standard "all safe revealed".
    
    cells_total = game.height * game.width
    if len(session["revealed"]) == (cells_total - session["mines_count"]):
        session["over"] = True
        session["won"] = True
        return jsonify({
            "status": "won",
            "board": get_board_state(session)
        })

    return jsonify({
        "status": "playing",
        "board": get_board_state(session)
    })

@app.route("/api/ai-move", methods=["POST"])
def get_ai_move():
    """
    Get a move suggestion from the AI.
    """
    data = request.get_json()
    game_id = data.get("game_id")
    
    if not game_id or game_id not in games:
        return jsonify({"error": "Invalid game ID"}), 404
        
    session = games[game_id]
    if session["over"]:
         return jsonify({"error": "Game is already over"}), 400
         
    ai = session["ai"]
    
    # Try safe move first
    move = ai.make_safe_move()
    if move:
        return jsonify({"move": move, "type": "safe"})
        
    # Fallback to random move
    move = ai.make_random_move()
    if move:
        return jsonify({"move": move, "type": "random"})
        
    return jsonify({"error": "No moves possible"}), 400

def get_board_state(session):
    """
    Helper to return the board state for the client.
    Hidden cells are None/null.
    Revealed cells show their count.
    Detonated mines show 'X'.
    """
    game = session["game"]
    revealed = session.get("revealed", set())
    board = []
    
    for r in range(game.height):
        row_data = []
        for c in range(game.width):
            if (r, c) in revealed:
                if game.is_mine((r, c)):
                    row_data.append("X")
                else:
                    row_data.append(game.nearby_mines((r, c)))
            else:
                row_data.append(None)
        board.append(row_data)
        
    return board

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
