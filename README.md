# AI-Powered MiniGames API 🎮

A unified Flask API hosting three classic games powered by Artificial Intelligence algorithms, designed for portfolio integration.

## 🚀 Features

### 1. Minesweeper (Inference Engine)
- **Algorithm**: Logical inference using propositional logic.
- **Capabilities**: Deduced safe moves, probability-based guessing when no safe move exists.
- **Endpoints**: `/api/minesweeper/*`

### 2. Tic-Tac-Toe (Minimax)
- **Algorithm**: Minimax with Alpha-Beta Pruning (optional).
- **Capabilities**: Unbeatable AI opponent.
- **Endpoints**: `/api/tictactoe/*`

### 3. Nim (Reinforcement Learning)
- **Algorithm**: Q-Learning (Reinforcement Learning).
- **Capabilities**: AI learns by playing 10,000 games against itself on server startup.
- **Endpoints**: `/api/nim/*`

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- pip

### Quick Start
1. **Clone the repository**
   ```bash
   git clone https://github.com/YourUsername/ai-games-api.git
   cd ai-games-api
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server**
   ```bash
   python app.py
   ```
   *Note: Finding optimal Nim strategies takes a few seconds on startup.*

4. **Play the Demo**
   Open [http://localhost:5000](http://localhost:5000) in your browser to test all games via the built-in dashboard.

---

## 📡 API Documentation

### Universal Response Format
All game endpoints generally return JSON. Errors return `{ "error": "message" }`.

### Minesweeper
- **New Game**: `POST /api/minesweeper/game`
  - Body: `{ "height": 8, "width": 8, "mines": 8 }`
- **Move**: `POST /api/minesweeper/move`
  - Body: `{ "game_id": "...", "row": 0, "col": 0 }`
- **AI Suggestion**: `POST /api/minesweeper/ai-move`
  - Body: `{ "game_id": "..." }`

### Tic-Tac-Toe
- **New Game**: `POST /api/tictactoe/game`
- **Move**: `POST /api/tictactoe/move`
  - Body: `{ "game_id": "...", "row": 0, "col": 0 }`
- **AI Move**: `POST /api/tictactoe/ai-move`
  - Body: `{ "game_id": "..." }`

### Nim
- **New Game**: `POST /api/nim/game`
  - Body: `{ "piles": [1, 3, 5, 7] }`
- **Move**: `POST /api/nim/move`
  - Body: `{ "game_id": "...", "pile": 0, "count": 1 }`
- **AI Move**: `POST /api/nim/ai-move`
  - Body: `{ "game_id": "..." }`

---

## 📦 Deployment

This project includes a `Procfile` for easy deployment to **Render**, **Heroku**, or **Railway**.

1. Push to GitHub.
2. Connect repository to hosting provider.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
