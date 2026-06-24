const socket = io();

// UI Elements
const joinScreen = document.getElementById('join-screen');
const gameScreen = document.getElementById('game-screen');
const roomInput = document.getElementById('room-input');
const joinBtn = document.getElementById('join-btn');
const boardDiv = document.getElementById('board');
const statusDisplay = document.getElementById('status-display');
const roleDisplay = document.getElementById('role-display');
const roomDisplay = document.getElementById('room-display');
const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendBtn = document.getElementById('send-btn');

let mySymbol = '';

// Initialize board UI
for (let i = 0; i < 9; i++) {
    const cell = document.createElement('div');
    cell.classList.add('cell');
    cell.dataset.index = i;
    cell.addEventListener('click', () => {
        socket.emit('move', { index: i });
    });
    boardDiv.appendChild(cell);
}

const cells = document.querySelectorAll('.cell');

// Join Room Logic
joinBtn.addEventListener('click', () => {
    const room = roomInput.value.trim();
    if (room) {
        socket.emit('join', { room: room });
        joinScreen.style.display = 'none';
        gameScreen.style.display = 'block';
        roomDisplay.innerText = `Room: ${room}`;
    }
});

// Socket Events
socket.on('assign_symbol', (data) => {
    mySymbol = data.symbol;
    roleDisplay.innerText = `You are playing as: ${mySymbol}`;
});

socket.on('update_board', (data) => {
    data.board.forEach((symbol, index) => {
        cells[index].innerText = symbol;
    });
    
    if (data.status === 'playing') {
        statusDisplay.innerText = data.turn === mySymbol ? "Your turn!" : "Opponent's turn...";
    }
});

socket.on('system_message', (data) => {
    addChatMessage('System', data.msg, true);
    if(data.msg.includes('Opponent disconnected')) {
         statusDisplay.innerText = "Waiting for opponent...";
    }
});

socket.on('game_over', (data) => {
    statusDisplay.innerText = data.message;
});

socket.on('board_reset', () => {
    cells.forEach(cell => cell.innerText = '');
});

socket.on('error', (data) => {
    alert(data.message);
    joinScreen.style.display = 'block';
    gameScreen.style.display = 'none';
});

// Chat Logic
sendBtn.addEventListener('click', () => {
    const msg = chatInput.value.trim();
    if (msg) {
        socket.emit('chat_message', { msg: msg });
        chatInput.value = '';
    }
});

socket.on('chat_message', (data) => {
    addChatMessage(`Player ${data.sender}`, data.msg, false);
});

function addChatMessage(sender, msg, isSystem) {
    const p = document.createElement('p');
    p.innerHTML = isSystem ? `<em>${msg}</em>` : `<strong>${sender}:</strong> ${msg}`;
    chatMessages.appendChild(p);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}