import chess
from typing import Optional

from engine import ChessEngine

class ChessGame:
    """Main chess game class for CLI gameplay"""
    
    def __init__(self):
        self.board = chess.Board()
        self.engine = ChessEngine(chess.BLACK)
        self.engine2 = ChessEngine(chess.WHITE)
        self.player_color = chess.WHITE
        
    def display_board(self):
        """Display the current board state"""
        print("\n" + "="*40)
        print("Current Board:")
        print("="*40)
        
        # Print column labels
        print("    a b c d e f g h")
        print("  " + "-" * 17)
        
        # Print board with row numbers
        board_str = str(self.board)
        lines = board_str.split('\n')
        
        for i, line in enumerate(lines):
            row_num = 8 - i
            formatted_line = ' '.join(line.split())
            print(f"{row_num} | {formatted_line}")
        
        print("  " + "-" * 17)
        print("    a b c d e f g h")
        print("="*40)
    
    def get_player_move(self) -> Optional[chess.Move]:
        """Get a move from the human player"""
        while True:
            try:
                move_input = input(f"\nEnter your move (e.g., 'e2e4' or 'quit'): ").strip()
                
                if move_input.lower() in ['quit', 'exit', 'q']:
                    return None
                
                # Try to parse the move
                move = chess.Move.from_uci(move_input)
                
                # Check if the move is legal
                if move in self.board.legal_moves:
                    return move
                else:
                    print("Invalid move! Please try again.")
                    #self.show_legal_moves()
                    
            except ValueError:
                print("Invalid move format! Use format like 'e2e4' or 'e7e8q' for promotion.")
                print("Type 'quit' to exit the game.")
    
    def show_legal_moves(self):
        """Show all legal moves for the current player"""
        legal_moves = list(self.board.legal_moves)
        if legal_moves:
            print(f"\nLegal moves ({len(legal_moves)}): ")
            moves_str = [str(move) for move in legal_moves[:20]]  # Show first 20 moves
            print(", ".join(moves_str))
            if len(legal_moves) > 20:
                print(f"... and {len(legal_moves) - 20} more moves")
        else:
            print("No legal moves available!")
    
    def show_game_info(self):
        """Display current game information"""
        print(f"\nTurn: {'White' if self.board.turn == chess.WHITE else 'Black'}")
        print(f"Move number: {self.board.fullmove_number}")
        
        if self.board.is_check():
            print("CHECK!")
        
        if self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            print(f"CHECKMATE! {winner} wins!")
        elif self.board.is_stalemate():
            print("STALEMATE! Game is a draw!")
        elif self.board.is_insufficient_material():
            print("DRAW! Insufficient material!")
        elif self.board.is_fifty_moves():
            print("DRAW! Fifty-move rule!")
        elif self.board.is_repetition():
            print("DRAW! Threefold repetition!")
    
    def play_game(self):
        """Main game loop"""
        print("Welcome to CLI Chess!")
        print("You are playing as White against a random-move engine.")
        print("Enter moves in UCI format (e.g., 'e2e4', 'e7e8q' for promotion)")
        print("Type 'quit' to exit the game.\n")
        
        while not self.board.is_game_over():
            self.display_board()
            self.show_game_info()
            
            '''if self.board.turn == self.player_color:
                # Player's turn
                print(f"\nYour turn ({'White' if self.player_color == chess.WHITE else 'Black'})")
                move = self.get_player_move()
                
                if move is None:  # Player wants to quit
                    print("Thanks for playing!")
                    return
                
                self.board.push(move)
                print(f"You played: {move}")'''
            if self.board.turn == self.player_color:
                print(f"\nEngine's turn ({'White' if self.player_color else 'Black'})")
                engine_move = self.engine2.get_move(self.board)
                if engine_move:
                    self.board.push(engine_move)
                    print(f"Engine played: {engine_move}")                  
                else:
                    print("Engine has no legal moves!")
                    break
                
                input("Press Enter to continue...")
                
            else:
                # Engine's turn
                print(f"\nEngine's turn ({'White' if not self.player_color else 'Black'})")
                engine_move = self.engine.get_move(self.board)
                
                if engine_move:
                    self.board.push(engine_move)
                    print(f"Engine played: {engine_move}")
                else:
                    print("Engine has no legal moves!")
                    break
                
                input("Press Enter to continue...")
        
        # Game over
        self.display_board()
        self.show_game_info()
        
        if self.board.is_checkmate():
            winner = "You" if self.board.turn != self.player_color else "Engine"
            print(f"\nGame Over! {winner} won by checkmate!")
        else:
            print(f"\nGame Over! Result: {self.board.result()}")
    
    def set_player_color(self, color: chess.Color):
        """Set the player's color"""
        self.player_color = color
        self.engine.set_color(not color)

def main():
    """Main function to start the game"""
    game = ChessGame()
    
    while True:
        color_choice = input("Choose your color (w/white or b/black): ").strip().lower()
        if color_choice in ['w', 'white']:
            game.set_player_color(chess.WHITE)
            break
        elif color_choice in ['b', 'black']:
            game.set_player_color(chess.BLACK)
            break
        else:
            print("Invalid choice! Please enter 'w' for white or 'b' for black.")
    
    game.play_game()

if __name__ == "__main__":
    main()