# Minesweeper AI

A pygame-powered recreation of Minesweeper that ships with an AI assistant capable of reasoning about safe moves and mines in real time. Launch the graphical runner to play by hand, request AI help, or watch the agent solve the grid on its own.

## Preview

| Instructions | Gameplay |
| --- | --- |
| ![Instructions preview](assets/images/preview-instructions.png) | ![Gameplay preview](assets/images/preview-gameplay.png) |

## Features

- Classic 8x8 grid with eight mines and polished UI elements.
- Toggleable AI helper that prioritizes provably safe moves before falling back to educated guesses.
- Visual indicators for revealed tiles, flags, and AI/game status.
- Simple scripts (`runner.py`, `minesweeper.py`) that can be reused for experiments or teaching constraint reasoning.
- `generate_previews.py` to rebuild the static snapshots when the UI changes.

## AI Idea & Theory

The solver follows the classic knowledge-based approach introduced in Harvard’s CS50AI track:

- **Propositional sentences** – Every time a safe square is revealed, the AI creates a `Sentence` containing all unknown neighbors plus the number of mines (`count`) touching that cluster. Each sentence is a constraint like `{(1,1), (1,2), (2,1)} = 1`.
- **Immediate deductions** – If a sentence’s `count` drops to zero, all cells inside are marked safe; if `count` equals the number of cells, all are mines. These facts are propagated to every other sentence through `mark_safe`/`mark_mine`.
- **Subset inference** – When one sentence’s cells are a strict subset of another, the AI subtracts them to derive a fresh constraint (`S2 − S1`, `count2 − count1`). This mirrors resolution in propositional logic and uncovers new safes/mines without guessing.
- **Move policy** – `make_safe_move` returns any known safe cell not yet clicked. Only when no safe move exists does the agent call `make_random_move`, sampling uniformly from the remaining unknown, non-mine cells to keep risk minimal.

Because the knowledge base is updated after every move, the AI steadily narrows uncertainty and rarely needs to guess on small boards, illustrating how logical inference can outperform naive probability in deterministic puzzles.

## Getting Started

### Requirements

- Python 3.10+
- `pygame` (install with `pip install -r requirements.txt`)

### Setup & Run

```bash
git clone https://github.com/Anshuman-cs50/AI-Minesweaper
cd minesweeper
python -m venv .venv
.venv\Scripts\activate    # PowerShell
pip install -r requirements.txt
python runner.py
```

The runner opens a window where you can click tiles, right-click to flag suspected mines, and use the AI Move button whenever you want assistance.

## Project Structure

- `minesweeper.py` – Core game board logic and AI knowledge base.
- `runner.py` – Pygame UI loop that connects player input and the AI.
- `generate_previews.py` – Utility to produce the README preview images in `assets/images/`.
- `assets/` – Fonts and icons referenced by the UI.

## Creating New Previews

If you tweak the UI and want updated screenshots, run:

```bash
python generate_previews.py
```

The script renders the instruction screen and an in-progress board using pygame's headless mode and overwrites `assets/images/preview-instructions.png` and `assets/images/preview-gameplay.png`.

## Contributing

Issues and pull requests are welcome. Feel free to experiment with different board sizes, alternative AI strategies, or QoL improvements (animations, sound cues, etc.). If you publish your fork, include animated GIFs or videos to showcase the solver in action!

