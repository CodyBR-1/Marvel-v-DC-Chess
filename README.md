Marvel vs. DC Hero Chess:

    • A full-stack web application that blends classic chess rules with superhero abilities, custom SVG pieces, hero emblems, and an AI opponent powered by Minimax search. You can play as either Marvel or DC across four difficulty levels, deploy one-time hero powers to turn the tide of battle, and track every move in the real-time battle log.

Features:

    • Choose to play as either the Marvel or DC roster 
    
    • Superhero Abilities (1x per game):
        •	Transform (Pawns): Reach the opposite back rank to transform into full Queen-movement form.
        •	Color Shift (Bishops): Step one square left or right (non-capturing) to switch square colors.
        •	Z/C-Leap (Knights): Leap in an extended Z/C-shape (+1 vertical step beyond a standard L-jump).
        •	Protective Shield (Rooks): Cast an invulnerable shield around yourself until your next turn.
        •	Pawn Pull (Queens): Relocate any friendly unpromoted pawn to an empty square adjacent to your Queen.
        •	Ally Respawn (Kings): Respawn a captured ally rank onto an empty square adjacent to your King.
        •	Minimax AI Opponent: Four difficulty tiers (Easy, Normal, Hard, Expert) featuring alpha-beta pruning, board evaluation, move ordering, and node/time budgets.
        
    • Real-time alerts for checks, blunders, mistakes, and strong plays.
    
    • Custom SVG chess pieces with hero color themes, hover tooltips detailing power readiness, and a slide-out battle log.

Tech Stack:

    • Programming Languages: Python, JavaScript (ES6+), HTML5, CSS3
    
    • Backend Frameworks & Libraries: FastAPI, Uvicorn, Pydantic
    
    • Frontend APIs: Browser Fetch API, AbortController, inline SVG graphics

What I Learned:

    •	To connect a Python rules engine to a vanilla JavaScript frontend using REST endpoints.
    
    •	To implement Minimax search with alpha-beta pruning, heuristic board scoring, and move ordering so the AI makes smart decisions quickly without freezing the server.
    
    •	To turn 6 asymmetric superhero mechanics and traditional chess constraints into deterministic validation rules and edge-case safeguards.
    
    •	To design a weighted heuristic evaluation model alongside strict latency budgets, cutting AI computation overhead while delivering real-time move quality insights (Blunder, Mistake, Strong Move) to players.


<img width="1893" height="1002" alt="image" src="https://github.com/user-attachments/assets/7c6e6a7c-e2d7-49f8-8937-f670a3b8a00e" />

