from __future__ import annotations
import math
import random
import time
from typing import Dict, List, Optional, Tuple
from .models import Action, BoardState
from .rules import apply_action, get_legal_actions, is_king_in_check, opponent_of

PIECE_VALUES: Dict[str, int] = {
    "pawn": 100,
    "knight": 320,
    "bishop": 330,
    "rook": 500,
    "queen": 900,
    "king": 20000,
}

DIFFICULTY_CONFIG: Dict[str, Tuple[int, float, int, int, float]] = {
    "easy": (1, 0.35, 100, 14, 0.25),
    "normal": (1, 0.08, 180, 18, 0.40),
    "hard": (2, 0.0, 300, 18, 0.65),
    "expert": (2, 0.0, 450, 22, 0.90),
}


def _board_signature(board: BoardState, maximizing: bool) -> tuple:
    cells = []
    for r in range(8):
        for c in range(8):
            p = board.grid[r][c]
            if p is None:
                cells.append(None)
            else:
                cells.append((
                    p.id,
                    p.side,
                    p.base_type,
                    p.active_emblem,
                    p.ability_used,
                    p.is_shielded,
                    p.is_promoted,
                ))
    return (
        board.turn_side,
        maximizing,
        tuple(cells),
        tuple(sorted(board.captured_ranks.get("marvel", []))),
        tuple(sorted(board.captured_ranks.get("dc", []))),
    )


def evaluate_board(board: BoardState, perspective_side: str) -> float:
    score = 0.0
    my_king = False
    opp_king = False

    for r in range(8):
        for c in range(8):
            piece = board.grid[r][c]
            if not piece:
                continue

            if piece.base_type == "king":
                if piece.side == perspective_side:
                    my_king = True
                else:
                    opp_king = True

            val = float(PIECE_VALUES.get(piece.base_type, 100))
            if piece.is_promoted:
                val += 250.0

            center_dist = abs(3.5 - r) + abs(3.5 - c)
            val += (7.0 - center_dist) * 4.0

            if piece.base_type == "pawn" and not piece.is_promoted:
                advance = (6 - r) if piece.side == "marvel" else (r - 1)
                if advance > 0:
                    val += advance * 18.0

            if not piece.ability_used and piece.ability_name != "none":
                if piece.ability_name == "respawn":
                    val += 120.0
                elif piece.ability_name in ("shield", "pawn_pull", "zc_leap"):
                    val += 40.0
                else:
                    val += 20.0

            if piece.is_shielded:
                val += 55.0

            if piece.side == perspective_side:
                score += val
            else:
                score -= val

    if not opp_king:
        return 100000.0
    if not my_king:
        return -100000.0

    return score


def _order_actions(board: BoardState, actions: List[Action]) -> List[Action]:
    def priority(act: Action) -> int:
        p = 0
        if act.kind in ("zc_leap", "pawn_pull", "respawn", "shield", "color_shift"):
            p += 15
        if act.to_pos:
            tr, tc = act.to_pos
            target = board.grid[tr][tc]
            if target:
                p += 50 + PIECE_VALUES.get(target.base_type, 0) // 10
        return p

    return sorted(actions, key=priority, reverse=True)


def minimax(
    board: BoardState,
    depth: int,
    alpha: float,
    beta: float,
    maximizing: bool,
    ai_side: str,
    memo: Dict[tuple, float],
    counter: List[int],
    max_nodes: int,
    max_branch: int,
    deadline: float,
) -> float:
    counter[0] += 1
    if depth <= 0 or counter[0] >= max_nodes or time.perf_counter() >= deadline:
        return evaluate_board(board, ai_side)

    sig = _board_signature(board, maximizing)
    if sig in memo:
        return memo[sig]

    legal = _order_actions(board, get_legal_actions(board, board.turn_side))[:max_branch]
    if not legal:
        in_chk = is_king_in_check(board, board.turn_side)
        val = (-100000.0 if board.turn_side == ai_side else 100000.0) if in_chk else 0.0
        memo[sig] = val
        return val

    if maximizing:
        best = -math.inf
        for act in legal:
            if counter[0] >= max_nodes or time.perf_counter() >= deadline:
                break
            try:
                nxt, _ = apply_action(board, act)
                val = minimax(
                    nxt, depth - 1, alpha, beta, False, ai_side, memo, counter, max_nodes, max_branch, deadline
                )
            except Exception:
                continue
            best = max(best, val)
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        if best == -math.inf:
            best = evaluate_board(board, ai_side)
        memo[sig] = best
        return best
    else:
        best = math.inf
        for act in legal:
            if counter[0] >= max_nodes or time.perf_counter() >= deadline:
                break
            try:
                nxt, _ = apply_action(board, act)
                val = minimax(
                    nxt, depth - 1, alpha, beta, True, ai_side, memo, counter, max_nodes, max_branch, deadline
                )
            except Exception:
                continue
            best = min(best, val)
            beta = min(beta, best)
            if beta <= alpha:
                break
        if best == math.inf:
            best = evaluate_board(board, ai_side)
        memo[sig] = best
        return best


def choose_ai_action(board: BoardState, difficulty: str = "normal") -> Optional[Action]:
    ai_side = board.turn_side
    legal = get_legal_actions(board, ai_side)
    if not legal:
        return None

    depth, noise, max_nodes, max_branch, max_seconds = DIFFICULTY_CONFIG.get(
        difficulty, (1, 0.08, 180, 18, 0.40)
    )
    deadline = time.perf_counter() + max_seconds
    ordered = _order_actions(board, legal)
    scored: List[Tuple[float, Action]] = []
    memo: Dict[tuple, float] = {}
    counter = [0]

    for act in ordered:
        try:
            nxt, _ = apply_action(board, act)
            val = minimax(
                nxt,
                max(0, depth - 1),
                -math.inf,
                math.inf,
                False,
                ai_side,
                memo,
                counter,
                max_nodes,
                max_branch,
                deadline,
            )
        except Exception:
            continue
        if noise > 0:
            val += random.uniform(-100.0 * noise, 100.0 * noise)
        scored.append((val, act))
        if counter[0] >= max_nodes or time.perf_counter() >= deadline:
            break

    if not scored:
        return legal[0]

    scored.sort(key=lambda item: item[0], reverse=True)
    if difficulty == "easy" and len(scored) > 1:
        return random.choice([item[1] for item in scored[: min(3, len(scored))]])
    return scored[0][1]


def analyze_player_move(before_board: BoardState, after_board: BoardState, player_side: str) -> Optional[dict]:
    before_score = evaluate_board(before_board, player_side)
    after_score = evaluate_board(after_board, player_side)
    delta = after_score - before_score

    if is_king_in_check(after_board, opponent_of(player_side)):
        return {"level": "check", "message": "Check! Opponent King is threatened."}
    if delta <= -300.0:
        return {"level": "blunder", "message": f"Blunder ({int(delta)} pts): Major material or tactical loss."}
    if delta <= -120.0:
        return {"level": "mistake", "message": f"Mistake ({int(delta)} pts): Position weakened."}
    if delta >= 250.0:
        return {"level": "great", "message": f"Strong move (+{int(delta)} pts)!"}
    return None