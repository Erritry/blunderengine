#!/usr/bin/env python3

import sys
import traceback
from typing import Optional
import chess

ENGINE_NAME = "BlunderEngine 6.2"
ENGINE_AUTHOR = "Erritry"


class BlunderEngine:
    PIECE_VALUES = {
        chess.PAWN: 1,
        chess.KNIGHT: 3,
        chess.BISHOP: 3,
        chess.ROOK: 5,
        chess.QUEEN: 9,
        chess.KING: 0,
    }

    def _opponent_mate_in_one(self, board: chess.Board) -> bool:
        if board.is_game_over():
            return False
        for move in board.legal_moves:
            board.push(move)
            mate = board.is_checkmate()
            board.pop()
            if mate:
                return True
        return False

    def _total_hanging_material(self, board: chess.Board) -> int:
        our_color = not board.turn
        total = 0
        for sq in chess.SQUARES:
            piece = board.piece_at(sq)
            if piece and piece.color == our_color:
                if board.is_attacked_by(board.turn, sq):
                    total += self.PIECE_VALUES[piece.piece_type]
        return total

    def _max_piece_opponent_can_capture(self, board: chess.Board) -> int:
        if board.is_game_over():
            return 0
        best = 0
        for move in board.legal_moves:
            if board.is_capture(move):
                victim = board.piece_at(move.to_square)
                if victim:
                    best = max(best, self.PIECE_VALUES[victim.piece_type])
        return best

    def _is_forbidden_move(self, board: chess.Board, move: chess.Move) -> bool:
        if board.is_capture(move):
            return True

        piece = board.piece_at(move.from_square)
        if piece and piece.piece_type in (chess.KNIGHT, chess.BISHOP):
            if piece.color == chess.WHITE and chess.square_rank(move.from_square) == 0:
                return True
            if piece.color == chess.BLACK and chess.square_rank(move.from_square) == 7:
                return True

        if move.promotion in (chess.QUEEN, chess.ROOK):
            return True

        board.push(move)
        try:
            if board.is_checkmate():
                return True
            if board.is_check():
                return True
        finally:
            board.pop()

        return False

    def _is_quiet_move(self, board: chess.Board, move: chess.Move) -> bool:
        if board.is_capture(move):
            return False
        board.push(move)
        try:
            if board.is_check() or board.is_checkmate():
                return False
        finally:
            board.pop()
        return True

    def choose_move(self, board: chess.Board) -> Optional[chess.Move]:
        legal = list(board.legal_moves)
        if not legal:
            return None

        allowed = [m for m in legal if not self._is_forbidden_move(board, m)]
        forced = False
        if not allowed:
            allowed = legal
            forced = True

        mate_blunders = []
        for move in allowed:
            board.push(move)
            opp_m1 = self._opponent_mate_in_one(board)
            risk = self._total_hanging_material(board)
            board.pop()
            if opp_m1:
                mate_blunders.append((risk, move))
        if mate_blunders:
            mate_blunders.sort(key=lambda x: (-x[0], x[1].uci()))
            return mate_blunders[0][1]

        scored = []
        for move in allowed:
            board.push(move)
            hanging = self._total_hanging_material(board)
            opp_capture = self._max_piece_opponent_can_capture(board)
            near_mate = 0
            if board.is_check():
                replies = len(list(board.legal_moves))
                if replies <= 2:
                    near_mate = 500
            board.pop()

            score = opp_capture * 1000 + hanging * 50 + near_mate

            if board.is_capture(move):
                victim = board.piece_at(move.to_square)
                attacker = board.piece_at(move.from_square)
                if victim and attacker:
                    score += (self.PIECE_VALUES[attacker.piece_type] -
                              self.PIECE_VALUES[victim.piece_type]) * 500

            if not forced and self._is_quiet_move(board, move):
                score += 10

            scored.append((score, move))

        scored.sort(key=lambda x: (-x[0], x[1].uci()))
        return scored[0][1]


class UciLoop:
    def __init__(self):
        self.board = chess.Board()
        self.engine = BlunderEngine()

    def send(self, msg: str):
        print(msg, flush=True)

    def _cmd_position(self, parts):
        idx = 1
        if idx >= len(parts):
            return
        if parts[idx] == "startpos":
            self.board = chess.Board()
            idx += 1
        elif parts[idx] == "fen":
            idx += 1
            fen_parts = []
            while idx < len(parts) and parts[idx] != "moves":
                fen_parts.append(parts[idx])
                idx += 1
            self.board = chess.Board(" ".join(fen_parts))

        if idx < len(parts) and parts[idx] == "moves":
            idx += 1
            for uci in parts[idx:]:
                try:
                    self.board.push_uci(uci)
                except Exception:
                    break

    def handle(self, line: str):
        parts = line.strip().split()
        if not parts:
            return
        cmd = parts[0].lower()

        if cmd == "uci":
            self.send(f"id name {ENGINE_NAME}")
            self.send(f"id author {ENGINE_AUTHOR}")
            self.send("uciok")

        elif cmd == "isready":
            self.send("readyok")

        elif cmd == "ucinewgame":
            self.board = chess.Board()

        elif cmd == "position":
            self._cmd_position(parts)

        elif cmd == "go":
            try:
                move = self.engine.choose_move(self.board)
                if move is None:
                    self.send("bestmove 0000")
                else:
                    self.send(f"bestmove {move.uci()}")
            except Exception as e:
                print(f"ERROR in go: {e}", file=sys.stderr)
                traceback.print_exc(file=sys.stderr)
                legal = list(self.board.legal_moves)
                if legal:
                    self.send(f"bestmove {legal[0].uci()}")
                else:
                    self.send("bestmove 0000")

        elif cmd == "stop":
            pass

        elif cmd == "quit":
            sys.exit(0)

    def run(self):
        for line in sys.stdin:
            try:
                self.handle(line)
            except SystemExit:
                raise
            except Exception as e:
                print(f"ERROR in handle: {e}", file=sys.stderr)
                traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    UciLoop().run()