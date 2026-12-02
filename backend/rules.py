from __future__ import annotations
from typing import List, Optional, Tuple
from .models import Action, BoardState, Coord, HeroPiece, RESPAWN_MAP

KNIGHT_OFFSETS: List[Coord] = [
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1),
]

ZC_LEAP_OFFSETS: List[Coord] = [
    (-3, -1), (-3, 1), (-2, -2), (-2, 2),
    (-1, -3), (-1, 3), (1, -3), (1, 3),
    (2, -2), (2, 2), (3, -1), (3, 1),
]

KING_OFFSETS: List[Coord] = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
]

BISHOP_DIRS: List[Coord] = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
ROOK_DIRS: List[Coord] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
QUEEN_DIRS: List[Coord] = BISHOP_DIRS + ROOK_DIRS

PAWN_RESPAWN_FALLBACK = {
    "marvel": ("Ally Recruit", "captain_america"),
    "dc": ("Ally Recruit", "superman"),
}


def in_bounds(r: int, c: int) -> bool:
    return 0 <= r < 8 and 0 <= c < 8


def opponent_of(side: str) -> str:
    return "dc" if side == "marvel" else "marvel"


def _consume_ability(piece: HeroPiece) -> None:
    piece.ability_used = True
    piece.ability_name = "none"


def _can_capture(attacker: HeroPiece, target: Optional[HeroPiece]) -> bool:
    if target is None or target.side == attacker.side or target.is_shielded:
        return False
    return True


def _sliding_moves(board: BoardState, r: int, c: int, piece: HeroPiece, dirs: List[Coord]) -> List[Action]:
    moves: List[Action] = []
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        while in_bounds(nr, nc):
            occupant = board.grid[nr][nc]
            if occupant is None:
                moves.append(Action("move", piece.id, (r, c), (nr, nc)))
            else:
                if _can_capture(piece, occupant):
                    moves.append(Action("move", piece.id, (r, c), (nr, nc)))
                break
            nr += dr
            nc += dc
    return moves


def _maybe_promote_pawn(piece: HeroPiece, row: int) -> List[str]:
    events: List[str] = []
    if piece.base_type == "pawn" and not piece.is_promoted:
        promo_row = 0 if piece.side == "marvel" else 7
        if row == promo_row:
            piece.is_promoted = True
            piece.base_type = "queen"
            piece.ability_used = True
            piece.ability_name = "none"
            events.append(f"{piece.name} transformed into {piece.active_name}!")
    return events


def generate_pseudo_actions(board: BoardState, side: str) -> List[Action]:
    actions: List[Action] = []
    forward = -1 if side == "marvel" else 1
    start_row = 6 if side == "marvel" else 1

    for r in range(8):
        for c in range(8):
            piece = board.grid[r][c]
            if not piece or piece.side != side:
                continue

            if piece.base_type == "pawn" and not piece.is_promoted:
                one_r = r + forward
                if in_bounds(one_r, c) and board.grid[one_r][c] is None:
                    actions.append(Action("move", piece.id, (r, c), (one_r, c)))
                    two_r = r + 2 * forward
                    if r == start_row and in_bounds(two_r, c) and board.grid[two_r][c] is None:
                        actions.append(Action("move", piece.id, (r, c), (two_r, c)))

                for dc in (-1, 1):
                    nc = c + dc
                    if in_bounds(one_r, nc) and _can_capture(piece, board.grid[one_r][nc]):
                        actions.append(Action("move", piece.id, (r, c), (one_r, nc)))

            elif piece.base_type == "knight":
                for dr, dc in KNIGHT_OFFSETS:
                    nr, nc = r + dr, c + dc
                    if in_bounds(nr, nc):
                        dest = board.grid[nr][nc]
                        if dest is None or _can_capture(piece, dest):
                            actions.append(Action("move", piece.id, (r, c), (nr, nc)))

            elif piece.base_type == "bishop":
                actions.extend(_sliding_moves(board, r, c, piece, BISHOP_DIRS))

            elif piece.base_type == "rook":
                actions.extend(_sliding_moves(board, r, c, piece, ROOK_DIRS))

            elif piece.base_type == "queen":
                actions.extend(_sliding_moves(board, r, c, piece, QUEEN_DIRS))

            elif piece.base_type == "king":
                for dr, dc in KING_OFFSETS:
                    nr, nc = r + dr, c + dc
                    if in_bounds(nr, nc):
                        dest = board.grid[nr][nc]
                        if dest is None or _can_capture(piece, dest):
                            actions.append(Action("move", piece.id, (r, c), (nr, nc)))

            if not piece.ability_used and piece.ability_name != "none":
                if piece.ability_name == "color_shift":
                    for dc in (-1, 1):
                        nc = c + dc
                        if in_bounds(r, nc) and board.grid[r][nc] is None:
                            actions.append(Action("color_shift", piece.id, (r, c), (r, nc)))

                elif piece.ability_name == "zc_leap":
                    for dr, dc in ZC_LEAP_OFFSETS:
                        nr, nc = r + dr, c + dc
                        if in_bounds(nr, nc):
                            dest = board.grid[nr][nc]
                            if dest is None or _can_capture(piece, dest):
                                actions.append(Action("zc_leap", piece.id, (r, c), (nr, nc)))

                elif piece.ability_name == "shield":
                    actions.append(Action("shield", piece.id, (r, c), (r, c)))

                elif piece.ability_name == "pawn_pull":
                    adjacent_empty = [
                        (r + dr, c + dc)
                        for dr, dc in KING_OFFSETS
                        if in_bounds(r + dr, c + dc) and board.grid[r + dr][c + dc] is None
                    ]
                    if adjacent_empty:
                        for pr in range(8):
                            for pc in range(8):
                                ally = board.grid[pr][pc]
                                if ally and ally.side == side and ally.base_type == "pawn" and not ally.is_promoted:
                                    for tr, tc in adjacent_empty:
                                        actions.append(Action("pawn_pull", piece.id, (pr, pc), (tr, tc)))

                elif piece.ability_name == "respawn":
                    side_respawns = RESPAWN_MAP.get(side, {})
                    available_ranks = sorted(
                        rank for rank in set(board.captured_ranks.get(side, []))
                        if rank in side_respawns or rank == "pawn"
                    )
                    if available_ranks:
                        for dr, dc in KING_OFFSETS:
                            sr, sc = r + dr, c + dc
                            if in_bounds(sr, sc) and board.grid[sr][sc] is None:
                                for rank in available_ranks:
                                    actions.append(Action("respawn", piece.id, (r, c), (sr, sc), rank))

    return actions


def is_square_attacked(board: BoardState, target_pos: Coord, attacker_side: str) -> bool:
    tr, tc = target_pos
    forward = -1 if attacker_side == "marvel" else 1

    pawn_origin_r = tr - forward
    for dc in (-1, 1):
        pc = tc + dc
        if in_bounds(pawn_origin_r, pc):
            p = board.grid[pawn_origin_r][pc]
            if p and p.side == attacker_side and p.base_type == "pawn" and not p.is_promoted and not p.is_shielded:
                return True

    for dr, dc in KNIGHT_OFFSETS:
        nr, nc = tr + dr, tc + dc
        if in_bounds(nr, nc):
            p = board.grid[nr][nc]
            if p and p.side == attacker_side and p.base_type == "knight" and not p.is_shielded:
                return True

    for dr, dc in KING_OFFSETS:
        nr, nc = tr + dr, tc + dc
        if in_bounds(nr, nc):
            p = board.grid[nr][nc]
            if p and p.side == attacker_side and p.base_type == "king" and not p.is_shielded:
                return True

    for dr, dc in ROOK_DIRS:
        nr, nc = tr + dr, tc + dc
        while in_bounds(nr, nc):
            p = board.grid[nr][nc]
            if p is not None:
                if p.side == attacker_side and p.base_type in ("rook", "queen") and not p.is_shielded:
                    return True
                break
            nr += dr
            nc += dc

    for dr, dc in BISHOP_DIRS:
        nr, nc = tr + dr, tc + dc
        while in_bounds(nr, nc):
            p = board.grid[nr][nc]
            if p is not None:
                if p.side == attacker_side and p.base_type in ("bishop", "queen") and not p.is_shielded:
                    return True
                break
            nr += dr
            nc += dc

    return False


def is_king_in_check(board: BoardState, side: str) -> bool:
    king_pos = board.find_king(side)
    if king_pos is None:
        return True
    return is_square_attacked(board, king_pos, opponent_of(side))


def apply_action(board: BoardState, action: Action) -> Tuple[BoardState, List[str]]:
    nxt = board.clone()
    events: List[str] = []
    acting_side = nxt.turn_side

    for r in range(8):
        for c in range(8):
            p = nxt.grid[r][c]
            if p and p.side == acting_side and p.is_shielded:
                p.is_shielded = False

    if action.kind in ("move", "zc_leap"):
        assert action.from_pos and action.to_pos
        fr, fc = action.from_pos
        tr, tc = action.to_pos
        piece = nxt.grid[fr][fc]
        if not piece:
            raise ValueError("No piece at source square")
        captured = nxt.grid[tr][tc]
        if captured:
            nxt.captured_ranks.setdefault(captured.side, []).append(captured.base_type)
            events.append(f"{piece.active_name} captured {captured.active_name}!")

        nxt.grid[fr][fc] = None
        nxt.grid[tr][tc] = piece
        piece.has_moved = True
        if action.kind == "zc_leap":
            _consume_ability(piece)
            events.append(f"{piece.active_name} used Z/C-Leap (now normal Knight)!")
        events.extend(_maybe_promote_pawn(piece, tr))

    elif action.kind == "color_shift":
        assert action.from_pos and action.to_pos
        fr, fc = action.from_pos
        tr, tc = action.to_pos
        piece = nxt.grid[fr][fc]
        if not piece or nxt.grid[tr][tc] is not None:
            raise ValueError("Invalid color_shift")
        nxt.grid[fr][fc] = None
        nxt.grid[tr][tc] = piece
        piece.has_moved = True
        _consume_ability(piece)
        events.append(f"{piece.active_name} shifted square color (now normal Bishop)!")

    elif action.kind == "shield":
        assert action.from_pos
        sr, sc = action.from_pos
        piece = nxt.grid[sr][sc]
        if not piece:
            raise ValueError("No piece to shield")
        piece.is_shielded = True
        _consume_ability(piece)
        events.append(f"{piece.active_name} activated a protective shield (now normal Rook)!")

    elif action.kind == "pawn_pull":
        assert action.from_pos and action.to_pos
        pr, pc = action.from_pos
        tr, tc = action.to_pos
        found = nxt.find_piece(action.actor_id)
        if not found:
            raise ValueError("Queen not found")
        _, queen = found
        pawn = nxt.grid[pr][pc]
        if not pawn or nxt.grid[tr][tc] is not None:
            raise ValueError("Invalid pawn_pull")
        nxt.grid[pr][pc] = None
        nxt.grid[tr][tc] = pawn
        pawn.has_moved = True
        _consume_ability(queen)
        events.append(f"{queen.active_name} relocated {pawn.active_name} (now normal Queen)!")
        events.extend(_maybe_promote_pawn(pawn, tr))

    elif action.kind == "respawn":
        assert action.to_pos and action.spawn_rank
        sr, sc = action.to_pos
        if nxt.grid[sr][sc] is not None:
            raise ValueError("Spawn square occupied")
        captured_pool = nxt.captured_ranks.get(acting_side, [])
        if action.spawn_rank not in captured_pool:
            raise ValueError("Rank not in captured pool")
        found = nxt.find_piece(action.actor_id)
        if not found:
            raise ValueError("King not found")

        captured_pool.remove(action.spawn_rank)
        _consume_ability(found[1])

        side_map = RESPAWN_MAP.get(acting_side, {})
        hero_name, emblem_key = side_map.get(
            action.spawn_rank,
            PAWN_RESPAWN_FALLBACK.get(acting_side, ("Ally Recruit", "captain_america")),
        )

        new_piece = HeroPiece(
            id=f"{acting_side}_respawn_{action.spawn_rank}_{nxt.move_count + 1}",
            name=hero_name,
            emblem_key=emblem_key,
            side=acting_side,
            base_type=action.spawn_rank,
            ability_name="none",
            ability_used=True,
            is_shielded=False,
            has_moved=True,
        )
        nxt.grid[sr][sc] = new_piece
        events.append(f"{found[1].active_name} respawned {hero_name} ({action.spawn_rank})!")

    else:
        raise ValueError(f"Unknown action kind: {action.kind}")

    nxt.move_count += 1
    nxt.turn_side = opponent_of(acting_side)
    return nxt, events


def get_legal_actions(board: BoardState, side: Optional[str] = None) -> List[Action]:
    target_side = side or board.turn_side
    sim_board = board.clone()
    sim_board.turn_side = target_side
    pseudo = generate_pseudo_actions(sim_board, target_side)
    legal: List[Action] = []
    for act in pseudo:
        after, _ = apply_action(sim_board, act)
        if not is_king_in_check(after, target_side):
            legal.append(act)
    return legal


def evaluate_game_status(board: BoardState) -> dict:
    current = board.turn_side
    legal = get_legal_actions(board, current)
    in_check = is_king_in_check(board, current)

    if len(legal) == 0:
        if in_check:
            return {"status": "checkmate", "winner": opponent_of(current), "in_check": True}
        return {"status": "stalemate", "winner": None, "in_check": False}

    return {"status": "playing", "winner": None, "in_check": in_check}