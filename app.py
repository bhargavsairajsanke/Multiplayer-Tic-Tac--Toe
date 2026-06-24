from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room
from game_logic import GameRoom

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

rooms = {}             
player_room_map = {}   



@app.route('/')
def index():
    return render_template('index.html')



@socketio.on('join')
def on_join(data):
    room_id = data['room']
    sid = request.sid

    if room_id not in rooms:
        rooms[room_id] = GameRoom(room_id)

    room = rooms[room_id]

    if not room.add_player(sid):
        emit('error', {'message': 'Room is full! Maximum 2 players.'}, to=sid)
        return

    join_room(room_id)
    player_room_map[sid] = room_id
    player_symbol = room.players[sid].symbol

    emit('system_message', {'msg': f'You joined as Player {player_symbol}. Waiting for opponent...' if room.status == 'waiting' else 'Opponent found!'}, to=sid)
    emit('assign_symbol', {'symbol': player_symbol}, to=sid)

    if room.status == 'playing':
        emit('system_message', {'msg': 'Game started!'}, to=room_id)
        broadcast_state(room_id)



@socketio.on('move')
def on_move(data):
    sid = request.sid
    room_id = player_room_map.get(sid)
    if not room_id:
        return

    room = rooms[room_id]
    index = data['index']

    if room.make_move(sid, index):
        broadcast_state(room_id)
        winner = room.check_winner()
        
        if winner:
            room.status = 'finished'
            msg = 'It is a Draw!' if winner == 'Draw' else f'Player {winner} wins!'
            emit('game_over', {'winner': winner, 'message': msg}, to=room_id)



@socketio.on('chat_message')
def on_chat(data):
    sid = request.sid
    room_id = player_room_map.get(sid)
    if room_id:
        symbol = rooms[room_id].players[sid].symbol
        emit('chat_message', {'sender': symbol, 'msg': data['msg']}, to=room_id)



@socketio.on('disconnect')
def on_disconnect():
    sid = request.sid
    room_id = player_room_map.get(sid)
    if room_id:
        room = rooms[room_id]
        room.remove_player(sid)
        leave_room(room_id)
        del player_room_map[sid]
        
        emit('system_message', {'msg': 'Opponent disconnected. Waiting for a new player...'}, to=room_id)
        emit('board_reset', {}, to=room_id)



def broadcast_state(room_id):
    room = rooms[room_id]
    socketio.emit('update_board', {
        'board': room.board,
        'turn': room.current_turn,
        'status': room.status
    }, to=room_id)




if __name__ == '__main__':
    socketio.run(app, debug=True)