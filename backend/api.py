from pathlib import Path
import traceback
from typing import Dict, Optional
import uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .ai import analyze_player_move, choose_ai_action
from .models import Action, BoardState, create_initial_board
from .rules import apply_action, evaluate_game_status, get_legal_actions

app = FastAPI(title="Superhero Chess API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def disable_static_cache(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


GAMES: Dict[str, dict] = {}


class NewGameRequest(BaseModel):
    player_side: str = "marvel"
    difficulty: str = "normal"


class ActionPayload(BaseModel):
    kind: str
    actor_id: str
    from_pos: Optional[list[int]] = None
    to_pos: Optional[list[int]] = None
    spawn_rank: Optional[str] = None


class ActRequest(BaseModel):
    game_id: str
    action: ActionPayload


class AiTurnRequest(BaseModel):
    game_id: str


def _serialize_board(board: BoardState) -> list[list[Optional[dict]]]:
    return [
        [cell.to_dict() if cell else None for cell in row]
        for row in board.grid
    ]


def _build_state_response(
    game_id: str,
    session: dict,
    events: list[str],
    warning: Optional[dict],
    ai_thinking: bool = False,
) -> dict:
    board: BoardState = session["board"]
    status = evaluate_game_status(board)
    legal = (
        get_legal_actions(board, board.turn_side)
        if (status["status"] == "playing" and not ai_thinking)
        else []
    )
    return {
        "game_id": game_id,
        "player_side": session["player_side"],
        "difficulty": session["difficulty"],
        "turn_side": board.turn_side,
        "move_count": board.move_count,
        "board": _serialize_board(board),
        "captured_ranks": board.captured_ranks,
        "legal_actions": [a.to_dict() for a in legal],
        "status": status["status"],
        "winner": status["winner"],
        "in_check": status["in_check"],
        "ai_thinking": ai_thinking,
        "events": events,
        "warning": warning,
    }


@app.post("/api/game/new")
def new_game(req: NewGameRequest):
    if req.player_side not in ("marvel", "dc"):
        raise HTTPException(status_code=400, detail="player_side must be 'marvel' or 'dc'")
    if req.difficulty not in ("easy", "normal", "hard", "expert"):
        raise HTTPException(status_code=400, detail="Invalid difficulty")

    game_id = str(uuid.uuid4())
    board = create_initial_board()
    session = {
        "board": board,
        "player_side": req.player_side,
        "difficulty": req.difficulty,
    }
    GAMES[game_id] = session
    ai_thinking = req.player_side == "dc"
    return _build_state_response(game_id, session, [], None, ai_thinking=ai_thinking)


@app.post("/api/game/act")
def act(req: ActRequest):
    try:
        session = GAMES.get(req.game_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session expired — click New Game")

        board: BoardState = session["board"]
        status = evaluate_game_status(board)
        if status["status"] != "playing":
            raise HTTPException(status_code=400, detail="Game is already over")

        if board.turn_side != session["player_side"]:
            raise HTTPException(status_code=400, detail="Wait for AI turn to finish")

        chosen = Action(
            kind=req.action.kind,
            actor_id=req.action.actor_id,
            from_pos=tuple(req.action.from_pos) if req.action.from_pos is not None else None,
            to_pos=tuple(req.action.to_pos) if req.action.to_pos is not None else None,
            spawn_rank=req.action.spawn_rank,
        )

        legal = get_legal_actions(board, board.turn_side)
        if chosen not in legal:
            raise HTTPException(status_code=400, detail="Illegal move or power action")

        before_board = board.clone()
        after_board, events = apply_action(board, chosen)
        warning = analyze_player_move(before_board, after_board, session["player_side"])
        session["board"] = after_board

        post_status = evaluate_game_status(after_board)
        ai_thinking = post_status["status"] == "playing" and after_board.turn_side != session["player_side"]

        return _build_state_response(req.game_id, session, events, warning, ai_thinking=ai_thinking)
    except HTTPException:
        raise
    except Exception as exc:
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"detail": f"Move error: {exc}"})


@app.post("/api/game/ai-turn")
def ai_turn(req: AiTurnRequest):
    try:
        session = GAMES.get(req.game_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session expired — click New Game")

        board: BoardState = session["board"]
        status = evaluate_game_status(board)
        events: list[str] = []

        if status["status"] == "playing" and board.turn_side != session["player_side"]:
            ai_act = choose_ai_action(board, session["difficulty"])
            if ai_act:
                after_board, ai_events = apply_action(board, ai_act)
                session["board"] = after_board
                events.extend(ai_events)

        return _build_state_response(req.game_id, session, events, None, ai_thinking=False)
    except HTTPException:
        raise
    except Exception as exc:
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"detail": f"AI error: {exc}"})


frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
assets_dir = frontend_dir / "assets"
if assets_dir.exists():
    app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")