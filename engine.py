import chess
import random
from typing import Optional

class ChessEngine:
    """Chess engine using minimax with alpha-beta pruning"""
    
    def __init__(self, color: chess.Color = chess.BLACK, depth: int = 3):
        self.color = color
        self.depth = depth
        self.piece_values = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100}
        self.capture_bonus = {chess.PAWN: 20, chess.ROOK: 30, chess.KNIGHT: 30, chess.BISHOP: 30, chess.QUEEN: 40, chess.KING: 50}
        self.threat_penalty = {chess.PAWN: -30, chess.ROOK: -40, chess.KNIGHT: -40, chess.BISHOP: -40, chess.QUEEN: -40, chess.KING: -50}
        self._init_piece_square_tables()
    
    def get_move(self, board: chess.Board) -> Optional[chess.Move]:
        if board.turn != self.color or not list(board.legal_moves):
            return None
        
        _, best_move = self._minimax(board, self.depth, float('-inf'), float('inf'), True)
        return best_move
    
    def _minimax(self, board, depth, alpha, beta, maximizing):
        if depth == 0 or board.is_game_over():
            return self._evaluate_position(board), None
        
        best_move = None
        moves = list(board.legal_moves)
        random.shuffle(moves)  # Add randomness for equal positions
        
        if maximizing:
            max_eval = float('-inf')
            for move in moves:
                board.push(move)
                eval_score, _ = self._minimax(board, depth - 1, alpha, beta, False)
                board.pop()
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for move in moves:
                board.push(move)
                eval_score, _ = self._minimax(board, depth - 1, alpha, beta, True)
                board.pop()
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval, best_move
    
    def _evaluate_position(self, board):
        if board.is_checkmate():
            return -10000 if board.turn == self.color else 10000
        if board.is_stalemate() or board.is_insufficient_material():
            return 0
        
        score = 0
        
        # Material balance + piece-square tables
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                # Base material value
                value = self.piece_values[piece.piece_type]
                # Add positional value from piece-square table
                positional_value = self._get_piece_square_value(piece.piece_type, square, piece.color, board)
                total_value = value * 100 + positional_value  # Scale material higher than positional
                
                score += total_value if piece.color == self.color else -total_value
        
        # Evaluate last move if exists
        if board.move_stack:
            last_move = board.move_stack[-1]
            score += self._evaluate_move(board, last_move)
        
        return score
    
    def _is_square_attacked(self, board, square, by_color):
        return board.is_attacked_by(by_color, square)
    
    def _evaluate_move(self, board, move):
        score = 0
        prev_board = board.copy()
        prev_board.pop()  # Get position before the move
        
        moving_piece = prev_board.piece_at(move.from_square)
        captured_piece = prev_board.piece_at(move.to_square)
        move_color = moving_piece.color if moving_piece else chess.WHITE
        
        # Adjust score based on whose move it was
        multiplier = 1 if move_color == self.color else -1
        
        # Check bonus
        if board.is_check():
            score += 20 * multiplier
        
        # Capture evaluation
        if captured_piece and moving_piece:
            # Base capture bonus
            score += self.capture_bonus[captured_piece.piece_type] * multiplier
            
            # Exchange evaluation (weaker taking stronger is good)
            exchange_value = self.piece_values[captured_piece.piece_type] - self.piece_values[moving_piece.piece_type]
            score += exchange_value * 10 * multiplier  # Scale the exchange bonus
        
        # Promotion bonus
        if move.promotion:
            score += 50 * multiplier  # Increased bonus for promotion
        
        # Remove check bonus
        if not board.is_check() and prev_board.is_check():
            score += 50 * multiplier
        
        # Threat penalty
        if self._is_square_attacked(board, move.to_square, not move_color):
            if moving_piece:
                score += self.threat_penalty[moving_piece.piece_type] * multiplier
        
        return score
    
    def _init_piece_square_tables(self):
        # Piece-square tables (from white's perspective, 8x8 arrays)
        self.pst = {
            chess.PAWN: [
                [0,  0,  0,  0,  0,  0,  0,  0],
                [50, 50, 50, 50, 50, 50, 50, 50],
                [10, 10, 20, 30, 30, 20, 10, 10],
                [5,  5, 10, 25, 25, 10,  5,  5],
                [0,  0,  0, 20, 20,  0,  0,  0],
                [5, -5,-10,  0,  0,-10, -5,  5],
                [5, 10, 10,-20,-20, 10, 10,  5],
                [0,  0,  0,  0,  0,  0,  0,  0]
            ],
            chess.KNIGHT: [
                [-50,-40,-30,-30,-30,-30,-40,-50],
                [-40,-20,  0,  0,  0,  0,-20,-40],
                [-30,  0, 10, 15, 15, 10,  0,-30],
                [-30,  5, 15, 20, 20, 15,  5,-30],
                [-30,  0, 15, 20, 20, 15,  0,-30],
                [-30,  5, 10, 15, 15, 10,  5,-30],
                [-40,-20,  0,  5,  5,  0,-20,-40],
                [-50,-40,-30,-30,-30,-30,-40,-50]
            ],
            chess.BISHOP: [
                [-20,-10,-10,-10,-10,-10,-10,-20],
                [-10,  0,  0,  0,  0,  0,  0,-10],
                [-10,  0,  5, 10, 10,  5,  0,-10],
                [-10,  5,  5, 10, 10,  5,  5,-10],
                [-10,  0, 10, 10, 10, 10,  0,-10],
                [-10, 10, 10, 10, 10, 10, 10,-10],
                [-10,  5,  0,  0,  0,  0,  5,-10],
                [-20,-10,-10,-10,-10,-10,-10,-20]
            ],
            chess.ROOK: [
                [0,  0,  0,  0,  0,  0,  0,  0],
                [5, 10, 10, 10, 10, 10, 10,  5],
                [-5,  0,  0,  0,  0,  0,  0, -5],
                [-5,  0,  0,  0,  0,  0,  0, -5],
                [-5,  0,  0,  0,  0,  0,  0, -5],
                [-5,  0,  0,  0,  0,  0,  0, -5],
                [-5,  0,  0,  0,  0,  0,  0, -5],
                [0,  0,  0,  5,  5,  0,  0,  0]
            ],
            chess.QUEEN: [
                [-20,-10,-10, -5, -5,-10,-10,-20],
                [-10,  0,  0,  0,  0,  0,  0,-10],
                [-10,  0,  5,  5,  5,  5,  0,-10],
                [-5,  0,  5,  5,  5,  5,  0, -5],
                [0,  0,  5,  5,  5,  5,  0, -5],
                [-10,  5,  5,  5,  5,  5,  0,-10],
                [-10,  0,  5,  0,  0,  0,  0,-10],
                [-20,-10,-10, -5, -5,-10,-10,-20]
            ],
            # King middlegame table
            chess.KING: [
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-20,-30,-30,-40,-40,-30,-30,-20],
                [-10,-20,-20,-20,-20,-20,-20,-10],
                [20, 20,  0,  0,  0,  0, 20, 20],
                [20, 30, 10,  0,  0, 10, 30, 20]
            ]
        }
        
        # King endgame table (when few pieces remain)
        self.king_endgame_pst = [
            [-50,-40,-30,-20,-20,-30,-40,-50],
            [-30,-20,-10,  0,  0,-10,-20,-30],
            [-30,-10, 20, 30, 30, 20,-10,-30],
            [-30,-10, 30, 40, 40, 30,-10,-30],
            [-30,-10, 30, 40, 40, 30,-10,-30],
            [-30,-10, 20, 30, 30, 20,-10,-30],
            [-30,-30,  0,  0,  0,  0,-30,-30],
            [-50,-30,-30,-30,-30,-30,-30,-50]
        ]
    
    def _get_piece_square_value(self, piece_type, square, is_white, board):
        rank, file = divmod(square, 8)
        
        # Use endgame king table if few pieces remain
        if piece_type == chess.KING and self._is_endgame(board):
            table = self.king_endgame_pst
        else:
            table = self.pst[piece_type]
        
        # Mirror table for black pieces (flip vertically)
        if not is_white:
            rank = 7 - rank
        
        return table[rank][file]
    
    def _is_endgame(self, board):
        # Simple endgame detection: <= 14 total pieces (excluding kings)
        piece_count = len([p for p in board.piece_map().values() if p.piece_type != chess.KING])
        return piece_count <= 14
    
    def set_color(self, color: chess.Color):
        self.color = color