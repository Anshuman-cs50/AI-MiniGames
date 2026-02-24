let gameId = null;
let board = null;
let gameOver = false;
let userTurn = true; // Simplified: Human is X and starts

const statusText = document.getElementById('status-text');
const cells = document.querySelectorAll('.cell');
const resetBtn = document.getElementById('reset-btn');

async function initGame() {
    statusText.innerText = "Initializing game...";
    gameOver = false;

    try {
        const response = await fetch('/api/tictactoe/game', { method: 'POST' });
        const data = await response.json();
        gameId = data.game_id;
        board = data.board;
        userTurn = (data.turn === 'X');
        updateBoard();
        statusText.innerText = userTurn ? "Your turn (X)" : "AI thinking...";

        if (!userTurn) {
            aiMove();
        }
    } catch (error) {
        statusText.innerText = "Error starting game.";
        console.error(error);
    }
}

function updateBoard() {
    cells.forEach(cell => {
        const r = cell.getAttribute('data-row');
        const c = cell.getAttribute('data-col');
        const value = board[r][c];
        cell.innerText = value || "";
        cell.className = "cell" + (value ? " " + value.toLowerCase() : "");
    });
}

async function handleMove(r, c) {
    if (gameOver || !userTurn || board[r][c]) return;

    try {
        const response = await fetch('/api/tictactoe/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId, row: parseInt(r), col: parseInt(c) })
        });
        const data = await response.json();

        if (data.error) {
            console.error(data.error);
            return;
        }

        board = data.board;
        updateBoard();

        if (data.status === 'over') {
            gameOver = true;
            statusText.innerText = data.winner ? `Winner: ${data.winner}` : "It's a draw!";
            if (data.winner === 'X') {
                confetti({
                    particleCount: 150,
                    spread: 70,
                    origin: { y: 0.6 }
                });
            }
            return;
        }

        userTurn = false;
        statusText.innerText = "AI thinking...";
        aiMove();

    } catch (error) {
        console.error(error);
    }
}

async function aiMove() {
    try {
        // First get the AI move from minimax
        const aiResponse = await fetch('/api/tictactoe/ai-move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId })
        });
        const aiData = await aiResponse.json();

        if (aiData.error) {
            console.error(aiData.error);
            return;
        }

        const [r, c] = aiData.move;

        // Execute the move
        const moveResponse = await fetch('/api/tictactoe/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId, row: r, col: c })
        });
        const moveData = await moveResponse.json();

        board = moveData.board;
        updateBoard();

        if (moveData.status === 'over') {
            gameOver = true;
            statusText.innerText = moveData.winner ? `Winner: ${moveData.winner}` : "It's a draw!";
            return;
        }

        userTurn = true;
        statusText.innerText = "Your turn (X)";

    } catch (error) {
        console.error(error);
    }
}

cells.forEach(cell => {
    cell.addEventListener('click', () => {
        const r = cell.getAttribute('data-row');
        const c = cell.getAttribute('data-col');
        handleMove(r, c);
    });
});

resetBtn.addEventListener('click', initGame);

// Start game
initGame();
