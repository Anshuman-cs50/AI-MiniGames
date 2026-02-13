# AI powered Tic-Tac-Toe game

A classic Tic-Tac-Toe game built with Python and Pygame, featuring an unbeatable AI opponent powered by the minimax algorithm.

## 🎮 Features

- **Interactive GUI**: Beautiful and intuitive graphical interface built with Pygame
- **AI Opponent**: Unbeatable AI using the minimax algorithm - play as X or O
- **Game States**: Clear visual feedback for game status (your turn, AI thinking, game over)
- **Play Again**: Easy restart functionality after each game
- **Cross-Platform**: Works on Windows, macOS, and Linux

## 📋 Requirements

- Python 3.6 or higher
- Pygame library

## 🚀 Installation

1. Clone this repository or download the project files:
   ```bash
   git clone <repository-url>
   cd tictactoe
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

   Or install pygame directly:
   ```bash
   pip install pygame
   ```

## 🎯 How to Play

1. Run the game:
   ```bash
   python runner.py
   ```

2. **Choose Your Player**: When the game starts, click either "Play as X" or "Play as O"
   - X always goes first
   - O goes second

3. **Make Your Move**: Click on any empty cell in the 3x3 grid to place your mark

4. **AI Turn**: The AI will automatically make its move after you (with a brief thinking delay)

5. **Win Conditions**: Get three of your marks in a row (horizontal, vertical, or diagonal) to win!

6. **Play Again**: After the game ends, click "Play Again" to start a new game

## 🎥 Demo Video

Watch the game in action! Here's a demo video showcasing the gameplay:

[![Tic-Tac-Toe Demo](https://img.youtube.com/vi/lqoKar-qrDk/0.jpg)](https://youtu.be/lqoKar-qrDk)


### Demo Video Features Shown:
- Game startup and player selection
- Interactive gameplay with mouse clicks
- AI opponent making optimal moves
- Win/loss/tie scenarios
- Play Again functionality

## 🧠 How It Works

### Game Logic (`tictactoe.py`)
- **Game State Management**: Tracks the board state, current player, and game status
- **Minimax Algorithm**: The AI uses minimax with optimal play - it will never lose!
- **Game Rules**: Implements standard Tic-Tac-Toe rules and win detection

### GUI (`runner.py`)
- **Pygame Interface**: Handles all visual elements and user interactions
- **Event Handling**: Manages mouse clicks, button presses, and game flow
- **Visual Feedback**: Shows game status, player turns, and game outcomes

## 📁 Project Structure

```
tictactoe/
├── runner.py              # Main game runner with Pygame GUI
├── tictactoe.py           # Core game logic and AI (minimax)
├── requirements.txt       # Python dependencies
├── OpenSans-Regular.ttf  # Font file for the GUI
└── README.md             # This file
```

## 🎓 About the AI

The AI opponent uses the **minimax algorithm**, which:
- Evaluates all possible game states
- Chooses the optimal move that maximizes its chances of winning
- Will never lose (best case: you tie, worst case: you lose)

This makes the game a great learning tool for understanding game theory and AI algorithms!

## 🛠️ Technical Details

- **Language**: Python 3
- **GUI Framework**: Pygame
- **Algorithm**: Minimax (with alpha-beta pruning potential)
- **Game Board**: 3x3 grid represented as a 2D list

## 📝 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Feel free to fork this project and submit pull requests for any improvements!

## 📧 Contact

For questions or suggestions, please open an issue in the repository.

---

**Enjoy playing Tic-Tac-Toe!** 🎮

