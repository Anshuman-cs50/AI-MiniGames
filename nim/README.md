# Nim Game with Q-Learning AI

A Python implementation of the classic Nim game featuring an AI opponent trained using Q-learning, a reinforcement learning algorithm.

## 📋 Table of Contents

- [Overview](#overview)
- [What is Nim?](#what-is-nim)
- [Algorithm: Q-Learning](#algorithm-q-learning)
- [Project Structure](#project-structure)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [How It Works](#how-it-works)
- [Algorithm Details](#algorithm-details)
- [Configuration](#configuration)

## 🎮 Overview

This project implements the Nim game where players take turns removing objects from piles. The game includes an AI opponent that learns optimal strategies through Q-learning, a reinforcement learning technique. The AI trains by playing against itself and gradually improves its decision-making abilities.

## 🎯 What is Nim?

Nim is a mathematical game of strategy in which two players take turns removing objects from distinct piles. On each turn, a player must remove at least one object, and may remove any number of objects provided they all come from the same pile. The player who removes the last object loses (misère play) or wins (normal play), depending on the variant.

**Default Configuration:**
- Initial piles: `[1, 3, 5, 7]` (4 piles with 1, 3, 5, and 7 objects respectively)
- The player who removes the last object wins

## 🤖 Algorithm: Q-Learning

This project uses **Q-Learning**, a model-free reinforcement learning algorithm that learns the value of an action in a particular state. The AI builds a Q-table that maps `(state, action)` pairs to Q-values, representing the expected future reward of taking that action in that state.

### Key Components:

1. **Q-Value**: A numerical value representing the quality of taking a specific action in a specific state
2. **Learning Rate (α)**: Controls how much new information overrides old information (default: 0.5)
3. **Epsilon (ε)**: Exploration rate - probability of choosing a random action vs. the best known action (default: 0.1)
4. **Reward System**:
   - `+1`: Winning the game
   - `-1`: Losing the game
   - `0`: Continuing the game

### Q-Learning Update Formula:

```
Q(s, a) ← Q(s, a) + α × [R + max(Q(s', a')) - Q(s, a)]
```

Where:
- `s` = current state
- `a` = action taken
- `R` = reward received
- `s'` = new state after action
- `α` = learning rate
- `max(Q(s', a'))` = best future reward estimate

## 📁 Project Structure

```
nim/
├── nim.py          # Main game implementation and AI
└── README.md       # This file
```

## ✨ Features

- **Nim Game Implementation**: Complete game logic with state management
- **Q-Learning AI**: Self-learning AI that improves through training
- **Interactive Play**: Play against the trained AI
- **Customizable Parameters**: Adjustable learning rate and exploration rate
- **Training Mode**: Train the AI by playing multiple games against itself
- **Game State Visualization**: Clear display of pile states during gameplay

## 🚀 Installation

No external dependencies required! This project uses only Python standard library modules:

- `math`
- `random`
- `time`

Simply ensure you have Python 3.x installed.

## 💻 Usage

### Training the AI

Train the AI by having it play against itself:

```python
from nim import train

# Train the AI by playing 10000 games
ai = train(10000)
```

The AI will learn optimal strategies through self-play. More training games generally lead to better performance.

### Playing Against the AI

After training, play against the AI:

```python
from nim import train, play

# Train the AI
ai = train(10000)

# Play against the AI
# human_player can be 0 (first) or 1 (second), or None for random
play(ai, human_player=0)
```

### Example Session

```python
# Train the AI
ai = train(10000)

# Play a game (you go first)
play(ai, human_player=0)
```

During gameplay:
1. The current state of all piles is displayed
2. If it's your turn, you'll be prompted to choose a pile and count
3. If it's the AI's turn, it will automatically make its move
4. The game continues until all objects are removed
5. The winner is announced

## 🔧 How It Works

### Game Flow

1. **Initialization**: Game starts with initial pile configuration `[1, 3, 5, 7]`
2. **Turn-Based Play**: Players alternate turns
3. **Action Selection**: 
   - Human: Input pile and count
   - AI: Uses Q-learning to choose optimal action
4. **State Update**: Piles are updated after each move
5. **Win Condition**: Player who removes the last object wins

### Training Process

1. **Self-Play**: AI plays against itself for N games
2. **Q-Value Updates**: After each game, Q-values are updated based on:
   - Actions taken
   - States visited
   - Final outcome (win/loss)
3. **Exploration vs. Exploitation**: 
   - During training: Uses epsilon-greedy strategy (explores random moves with probability ε)
   - During play: Uses best known action (exploitation only)

### State Representation

- **State**: Tuple of remaining objects in each pile, e.g., `(1, 3, 5, 7)`
- **Action**: Tuple `(pile_index, count)` representing removing `count` objects from `pile_index`
- **Q-Table**: Dictionary mapping `(state, action)` → Q-value

## 📊 Algorithm Details

### Q-Learning Implementation

The `NimAI` class implements Q-learning with the following methods:

- **`get_q_value(state, action)`**: Retrieves Q-value for a state-action pair (defaults to 0)
- **`update_q_value(...)`**: Updates Q-value using the Q-learning formula
- **`best_future_reward(state)`**: Finds the maximum Q-value for all possible actions in a state
- **`choose_action(state, epsilon)`**: Selects action using epsilon-greedy strategy
- **`update(...)`**: Main update function called after each move

### Epsilon-Greedy Strategy

During training, the AI uses epsilon-greedy action selection:
- With probability `ε` (epsilon): Choose a random action (exploration)
- With probability `1-ε`: Choose the action with highest Q-value (exploitation)

This balance allows the AI to:
- **Explore**: Try new strategies and discover better moves
- **Exploit**: Use learned knowledge to make optimal decisions

### Reward Structure

- **Winning Move**: `+1` reward for the winning player
- **Losing Move**: `-1` reward for the losing player
- **Intermediate Moves**: `0` reward (no immediate feedback)

The AI learns by associating actions with their long-term consequences.

## ⚙️ Configuration

### Adjustable Parameters

When creating a `NimAI` instance:

```python
ai = NimAI(alpha=0.5, epsilon=0.1)
```

- **`alpha`** (learning rate): 
  - Range: 0.0 to 1.0
  - Higher = faster learning, more volatile
  - Lower = slower learning, more stable
  - Default: `0.5`

- **`epsilon`** (exploration rate):
  - Range: 0.0 to 1.0
  - Higher = more exploration, less exploitation
  - Lower = less exploration, more exploitation
  - Default: `0.1`

### Custom Initial Piles

You can customize the initial game configuration:

```python
game = Nim(initial=[2, 4, 6, 8])  # Custom pile configuration
```

## 🎓 Learning Outcomes

After sufficient training, the AI learns:
- Optimal moves in various game states
- How to force the opponent into losing positions
- Strategic patterns that lead to victory

The Q-table grows as the AI encounters new states, building a comprehensive strategy guide through experience.

## 📝 Notes

- The AI improves with more training games
- Training time increases with the number of games
- The Q-table is stored in memory and persists for the AI instance
- For best results, train with 10,000+ games

## 🎯 Future Enhancements

Potential improvements:
- Save/load trained AI models
- Different game variants (misère play, multiple pile configurations)
- Visualization of Q-values and learning progress
- Tournament mode with multiple AI players
- Performance metrics and statistics

---

**Enjoy playing Nim with your AI opponent!** 🎮

