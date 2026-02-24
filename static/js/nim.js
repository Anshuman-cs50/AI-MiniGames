let gameId = null;
let piles = [];
let gameOver = false;
let userTurn = true;

const board = document.getElementById('nim-board');
const statusText = document.getElementById('status-text');
const resetBtn = document.getElementById('reset-btn');

async function initGame() {
    gameOver = false;
    statusText.innerText = "Initializing Nim AI...";

    try {
        const response = await fetch('/api/nim/game', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ piles: [1, 3, 5, 7] })
        });
        const data = await response.json();

        gameId = data.game_id;
        piles = data.piles;
        userTurn = (data.turn === 'human');

        renderBoard();
        statusText.innerText = userTurn ? "Your turn - select items from one pile" : "AI is thinking...";

        if (!userTurn) {
            setTimeout(aiMove, 1000);
        }
    } catch (error) {
        console.error(error);
        statusText.innerText = "Error starting game.";
    }
}

function renderBoard() {
    board.innerHTML = '';

    piles.forEach((count, pileIdx) => {
        const pileEl = document.createElement('div');
        pileEl.className = 'pile';
        pileEl.dataset.idx = pileIdx;

        for (let i = 0; i < count; i++) {
            const item = document.createElement('div');
            item.className = 'nim-item';
            item.dataset.pile = pileIdx;
            item.dataset.count = i + 1; // Number of items that would be removed if this is the topmost selected

            item.addEventListener('mouseenter', () => highlightItems(pileIdx, i));
            item.addEventListener('mouseleave', clearHighlights);
            item.addEventListener('click', () => handleMove(pileIdx, count - i));

            pileEl.appendChild(item);
        }

        const label = document.createElement('div');
        label.className = 'pile-label';
        label.innerText = `Pile ${pileIdx + 1}`;
        // Note: label is outside the reverse-flex flow if we are not careful
        // Actually pile is column-reverse, so label should be added last to appear at the bottom

        const wrapper = document.createElement('div');
        wrapper.style.display = 'flex';
        wrapper.style.flexDirection = 'column';
        wrapper.style.alignItems = 'center';
        wrapper.appendChild(pileEl);
        wrapper.appendChild(label);

        board.appendChild(wrapper);
    });
}

function highlightItems(pileIdx, itemIdx) {
    if (!userTurn || gameOver) return;
    const items = document.querySelectorAll(`.nim-item[data-pile="${pileIdx}"]`);
    items.forEach((item, idx) => {
        if (idx >= itemIdx) {
            item.classList.add('selected');
        }
    });
}

function clearHighlights() {
    document.querySelectorAll('.nim-item').forEach(item => {
        item.classList.remove('selected');
    });
}

async function handleMove(pileIdx, removeCount) {
    if (!userTurn || gameOver) return;

    try {
        const response = await fetch('/api/nim/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId, pile: pileIdx, count: removeCount })
        });
        const data = await response.json();

        if (data.error) {
            console.error(data.error);
            return;
        }

        piles = data.piles;
        renderBoard();

        if (data.status === 'over') {
            gameOver = true;
            statusText.innerText = `Game Over! Winner: ${data.winner}`;
            return;
        }

        userTurn = false;
        statusText.innerText = "AI is thinking...";
        setTimeout(aiMove, 1000);

    } catch (error) {
        console.error(error);
    }
}

async function aiMove() {
    try {
        const response = await fetch('/api/nim/ai-move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId })
        });
        const data = await response.json();

        piles = data.piles;
        renderBoard();

        if (data.status === 'over') {
            gameOver = true;
            statusText.innerText = `Game Over! Winner: ${data.winner}`;
            return;
        }

        userTurn = true;
        statusText.innerText = "Your turn - select items from one pile";

    } catch (error) {
        console.error(error);
    }
}

resetBtn.addEventListener('click', initGame);

// Start game
initGame();
