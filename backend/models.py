from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

Coord = Tuple[int, int]  

EMBLEM_FILES: Dict[str, str] = {
    "bruce_banner": "BruceBannerEmblem.png",
    "hulk": "HulkEmblem.png",
    "hank_mccoy": "HankMcCoyEmblem.png",
    "beast": "BeastEmblem.png",
    "doctor_strange": "DoctorStrangeEmblem.png",
    "scarlet_witch": "ScarlettWitchEmblem.png",
    "spider_man": "Spider-ManEmblem.png",
    "black_panther": "BlackPantherEmblem.png",
    "iron_man": "IronManEmblem.png",
    "captain_america": "CaptainAmerica.png",
    "storm": "StormEmblem.png",
    "professor_x": "ProfessorXEmblem.png",
    "cyclops": "CyclopsEmblem.png",
    "jean_grey": "JeanGreyEmblem.png",
    "rogue": "RogueEmblem.png",
    "wolverine": "WolverineEmblem.png",
    "billy_batson": "BillyBatsonEmblem.png",
    "shazam": "SHAZAMEmblem.png",
    "ronnie_raymond": "RonnieRaymondEmblem.png",
    "firestorm": "FirestormEmblem.png",
    "raven": "RavenEmblem.png",
    "zatanna": "ZatannaEmblem.png",
    "flash": "FlashEmblem.png",
    "static_shock": "StaticShockEmblem.png",
    "superman": "SupermanEmblem.png",
    "aquaman": "AquamanEmblem.png",
    "wonder_woman": "WonderWomanEmblem.png",
    "batman": "BatmanEmblem.png",
    "nightwing": "NightwingEmblem.png",
    "red_robin": "RedRobinEmblem.png",
    "damian_wayne": "DamianWayneEmblem.png",
    "red_hood": "RedHoodEmblem.png",
}

RESPAWN_MAP: Dict[str, Dict[str, Tuple[str, str]]] = {
    "marvel": {
        "knight": ("Cyclops", "cyclops"),
        "bishop": ("Jean Grey", "jean_grey"),
        "queen": ("Rogue", "rogue"),
        "rook": ("Wolverine", "wolverine"),
    },
    "dc": {
        "knight": ("Nightwing", "nightwing"),
        "bishop": ("Red Robin", "red_robin"),
        "queen": ("Damian Wayne", "damian_wayne"),
        "rook": ("Red Hood", "red_hood"),
    },
}


@dataclass(frozen=True)
class Action:
    kind: str  
    actor_id: str
    from_pos: Optional[Coord] = None
    to_pos: Optional[Coord] = None
    spawn_rank: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "kind": self.kind,
            "actor_id": self.actor_id,
            "from_pos": list(self.from_pos) if self.from_pos else None,
            "to_pos": list(self.to_pos) if self.to_pos else None,
            "spawn_rank": self.spawn_rank,
        }


@dataclass
class HeroPiece:
    id: str
    name: str
    emblem_key: str
    side: str 
    base_type: str  
    ability_name: str
    ability_used: bool = False
    is_shielded: bool = False
    promoted_name: Optional[str] = None
    promoted_emblem: Optional[str] = None
    is_promoted: bool = False
    has_moved: bool = False

    @property
    def active_name(self) -> str:
        return self.promoted_name if (self.is_promoted and self.promoted_name) else self.name

    @property
    def active_emblem(self) -> str:
        return self.promoted_emblem if (self.is_promoted and self.promoted_emblem) else self.emblem_key

    @property
    def emblem_url(self) -> str:
        return f"/assets/emblems/{EMBLEM_FILES[self.active_emblem]}"

    def clone(self) -> HeroPiece:
        return HeroPiece(
            id=self.id,
            name=self.name,
            emblem_key=self.emblem_key,
            side=self.side,
            base_type=self.base_type,
            ability_name=self.ability_name,
            ability_used=self.ability_used,
            is_shielded=self.is_shielded,
            promoted_name=self.promoted_name,
            promoted_emblem=self.promoted_emblem,
            is_promoted=self.is_promoted,
            has_moved=self.has_moved,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.active_name,
            "base_hero_name": self.name,
            "emblem_key": self.active_emblem,
            "emblem_url": self.emblem_url,
            "side": self.side,
            "piece_type": self.base_type,
            "ability_name": self.ability_name,
            "ability_used": self.ability_used,
            "is_shielded": self.is_shielded,
            "is_promoted": self.is_promoted,
        }


@dataclass
class BoardState:
    grid: List[List[Optional[HeroPiece]]]
    turn_side: str = "marvel"
    captured_ranks: Dict[str, List[str]] = field(
        default_factory=lambda: {"marvel": [], "dc": []}
    )
    move_count: int = 0

    def clone(self) -> BoardState:
        return BoardState(
            grid=[[cell.clone() if cell else None for cell in row] for row in self.grid],
            turn_side=self.turn_side,
            captured_ranks={k: list(v) for k, v in self.captured_ranks.items()},
            move_count=self.move_count,
        )

    def find_piece(self, piece_id: str) -> Optional[Tuple[Coord, HeroPiece]]:
        for r in range(8):
            for c in range(8):
                p = self.grid[r][c]
                if p and p.id == piece_id:
                    return (r, c), p
        return None

    def find_king(self, side: str) -> Optional[Coord]:
        for r in range(8):
            for c in range(8):
                p = self.grid[r][c]
                if p and p.side == side and p.base_type == "king":
                    return (r, c)
        return None


def create_initial_board() -> BoardState:
    grid: List[List[Optional[HeroPiece]]] = [[None for _ in range(8)] for _ in range(8)]

    dc_back = [
        HeroPiece("dc_rook_1", "Superman", "superman", "dc", "rook", "shield"),
        HeroPiece("dc_knight_1", "The Flash", "flash", "dc", "knight", "zc_leap"),
        HeroPiece("dc_bishop_1", "Raven", "raven", "dc", "bishop", "color_shift"),
        HeroPiece("dc_queen", "Wonder Woman", "wonder_woman", "dc", "queen", "pawn_pull"),
        HeroPiece("dc_king", "Batman", "batman", "dc", "king", "respawn"),
        HeroPiece("dc_bishop_2", "Zatanna", "zatanna", "dc", "bishop", "color_shift"),
        HeroPiece("dc_knight_2", "Static Shock", "static_shock", "dc", "knight", "zc_leap"),
        HeroPiece("dc_rook_2", "Aquaman", "aquaman", "dc", "rook", "shield"),
    ]
    for col, piece in enumerate(dc_back):
        grid[0][col] = piece

    for col in range(8):
        if col < 4:
            grid[1][col] = HeroPiece(
                f"dc_pawn_b_{col+1}",
                "Billy Batson",
                "billy_batson",
                "dc",
                "pawn",
                "transform_queen",
                promoted_name="SHAZAM",
                promoted_emblem="shazam",
            )
        else:
            grid[1][col] = HeroPiece(
                f"dc_pawn_r_{col-3}",
                "Ronnie Raymond",
                "ronnie_raymond",
                "dc",
                "pawn",
                "transform_queen",
                promoted_name="Firestorm",
                promoted_emblem="firestorm",
            )

    for col in range(8):
        if col < 4:
            grid[6][col] = HeroPiece(
                f"marvel_pawn_b_{col+1}",
                "Bruce Banner",
                "bruce_banner",
                "marvel",
                "pawn",
                "transform_queen",
                promoted_name="Hulk",
                promoted_emblem="hulk",
            )
        else:
            grid[6][col] = HeroPiece(
                f"marvel_pawn_h_{col-3}",
                "Hank McCoy",
                "hank_mccoy",
                "marvel",
                "pawn",
                "transform_queen",
                promoted_name="Beast",
                promoted_emblem="beast",
            )

    marvel_back = [
        HeroPiece("marvel_rook_1", "Iron Man", "iron_man", "marvel", "rook", "shield"),
        HeroPiece("marvel_knight_1", "Spider-Man", "spider_man", "marvel", "knight", "zc_leap"),
        HeroPiece("marvel_bishop_1", "Doctor Strange", "doctor_strange", "marvel", "bishop", "color_shift"),
        HeroPiece("marvel_queen", "Storm", "storm", "marvel", "queen", "pawn_pull"),
        HeroPiece("marvel_king", "Professor X", "professor_x", "marvel", "king", "respawn"),
        HeroPiece("marvel_bishop_2", "Scarlet Witch", "scarlet_witch", "marvel", "bishop", "color_shift"),
        HeroPiece("marvel_knight_2", "Black Panther", "black_panther", "marvel", "knight", "zc_leap"),
        HeroPiece("marvel_rook_2", "Captain America", "captain_america", "marvel", "rook", "shield"),
    ]
    for col, piece in enumerate(marvel_back):
        grid[7][col] = piece

    return BoardState(grid=grid, turn_side="marvel")