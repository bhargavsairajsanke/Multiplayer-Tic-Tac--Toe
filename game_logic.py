class Player:
    def __init__(self, sid, symbol):
        self.sid = sid          # Socket ID
        self.symbol = symbol    # 'X' or 'O'

class GameRoom:
    def __init__(self, room_id):
        self.room_id = room_id
        self.players = {}       # Dictionary mapping sid to Player object
        self.board = [""] * 9
        self.current_turn = "X"
        self.status = "waiting" # States: 'waiting', 'playing', 'finished'

    def add_player(self, sid):
        if len(self.players) >= 2:
            return False # Room capacity limit reached
        
        symbol = "X" if not self.players else "O"
        self.players[sid] = Player(sid, symbol)
        
        if len(self.players) == 2:
            self.status = "playing"
        return True

    def remove_player(self, sid):
        if sid in self.players:
            del self.players[sid]
            self.status = "waiting"
            self.board = [""] * 9
            self.current_turn = "X"

    def make_move(self, sid, index):
        if self.status != "playing" or index < 0 or index > 8 or self.board[index] != "":
            return False
        
        player = self.players.get(sid)
        if not player or player.symbol != self.current_turn:
            return False # Not this player's turn

        self.board[index] = player.symbol
        self.current_turn = "O" if self.current_turn == "X" else "X"
        return True

    def check_winner(self):
        # Winning index combinations
        win_conditions = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8), # Rows
            (0, 3, 6), (1, 4, 7), (2, 5, 8), # Columns
            (0, 4, 8), (2, 4, 6)             # Diagonals
        ]
        for a, b, c in win_conditions:
            if self.board[a] and self.board[a] == self.board[b] == self.board[c]:
                return self.board[a] # Returns 'X' or 'O'
        
        if "" not in self.board:
            return "Draw"
            
        return None