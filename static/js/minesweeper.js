let gameId = null;
let boardHeight = 8;
let boardWidth = 8;
let mineCount = 8;
let gameOver = false;
let flags = new Set();

const grid = document.getElementById('mines-grid');
const statusText = document.getElementById('status-text');
const mineCountEl = document.getElementById('mine-count');
const flagCountEl = document.getElementById('flag-count');
const resetBtn = document.getElementById('reset-btn');
const aiBtn = document.getElementById('ai-btn');

async function initGame() {
    gameOver = false;
    flags.clear();
    statusText.innerText = "Initializing field...";

    try {
        const response = await fetch('/api/minesweeper/game', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ height: 8, width: 8, mines: 8 })
        });
        const data = await response.json();

        gameId = data.game_id;
        boardHeight = data.height;
        boardWidth = data.width;
        mineCount = data.mines;

        mineCountEl.innerText = mineCount;
        flagCountEl.innerText = "0";
        statusText.innerText = "Find the mines!";

        renderGrid();
    } catch (error) {
        console.error(error);
        statusText.innerText = "Error starting game.";
    }
}

function renderGrid() {
    grid.innerHTML = '';
    grid.style.setProperty('--cols', boardWidth);

    for (let r = 0; r < boardHeight; r++) {
        for (let c = 0; c < boardWidth; c++) {
            const cell = document.createElement('div');
            cell.className = 'mine-cell';
            cell.dataset.row = r;
            cell.dataset.col = c;

            cell.addEventListener('click', () => handleMove(r, c));
            cell.addEventListener('contextmenu', (e) => {
                e.preventDefault();
                toggleFlag(r, c, cell);
            });

            grid.appendChild(cell);
        }
    }
}

function toggleFlag(r, c, cellEl) {
    if (gameOver) return;
    const key = `${r},${c}`;

    if (cellEl.classList.contains('revealed')) return;

    if (flags.has(key)) {
        flags.delete(key);
        cellEl.classList.remove('flagged');
        cellEl.innerText = '';
    } else {
        flags.add(key);
        cellEl.classList.add('flagged');
        cellEl.innerText = '🚩';
    }

    flagCountEl.innerText = flags.size;
}

async function handleMove(r, c) {
    if (gameOver) return;
    const key = `${r},${c}`;
    if (flags.has(key)) return;

    try {
        const response = await fetch('/api/minesweeper/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId, row: r, col: c })
        });
        const data = await response.json();

        updateGrid(data.board);

        if (data.status === 'lost') {
            gameOver = true;
            statusText.innerText = "BOOM! Game Over.";
        } else if (data.status === 'won') {
            gameOver = true;
            statusText.innerText = "Congratulations! You found all mines.";
            confetti({
                particleCount: 200,
                spread: 90,
                origin: { y: 0.6 }
            });
        }
    } catch (error) {
        console.error(error);
    }
}

function updateGrid(board) {
    const cells = document.querySelectorAll('.mine-cell');
    cells.forEach(cell => {
        const r = parseInt(cell.dataset.row);
        const c = parseInt(cell.dataset.col);
        const val = board[r][c];

        if (val !== null) {
            cell.classList.add('revealed');
            if (val === 'X') {
                cell.classList.add('mine');
                cell.innerText = '💣';
            } else {
                cell.innerText = val === 0 ? '' : val;
                if (val > 0) cell.classList.add(`num-${val}`);
            }
        }
    });
}

async function getHint() {
    if (gameOver) return;

    statusText.innerText = "AI thinking...";
    try {
        const response = await fetch('/api/minesweeper/ai-move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId })
        });
        const data = await response.json();

        if (data.move) {
            const [r, c] = data.move;
            const cell = document.querySelector(`.mine-cell[data-row="${r}"][data-col="${c}"]`);

            // Highlight hint
            cell.style.boxShadow = "0 0 15px var(--accent-color)";
            statusText.innerText = `AI suggests move at (${r}, ${c}) [${data.type}]`;

            setTimeout(() => {
                cell.style.boxShadow = "";
            }, 2000);
        } else {
            statusText.innerText = "AI could not find a safe move.";
        }
    } catch (error) {
        console.error(error);
        statusText.innerText = "AI error.";
    }
}

resetBtn.addEventListener('click', initGame);
aiBtn.addEventListener('click', getHint);

// Start game
initGame();
