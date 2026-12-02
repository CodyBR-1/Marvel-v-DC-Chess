const API_BASE = "";

let state = null;
let selectedPieceId = null;
let highlightedTargets = new Map();
let isSubmitting = false;
let isAiTurnActive = false;
let gameToken = 0;

const boardEl = document.getElementById("board");
const turnBannerEl = document.getElementById("turnBanner");
const thinkingBadgeEl = document.getElementById("thinkingBadge");
const warningBannerEl = document.getElementById("warningBanner");
const abilityBarEl = document.getElementById("abilityBar");
const eventLogEl = document.getElementById("eventLog");
const tooltipEl = document.getElementById("heroTooltip");
const logDrawerEl = document.getElementById("logDrawer");

const HERO_THEMES = {
  bruce_banner:   { fill: "#4c1d95", trim: "#4ade80" },
  hulk:           { fill: "#16a34a", trim: "#9333ea" },
  hank_mccoy:     { fill: "#1d4ed8", trim: "#facc15" },
  beast:          { fill: "#1e40af", trim: "#fbbf24" },
  doctor_strange: { fill: "#1e3a8a", trim: "#dc2626" },
  scarlet_witch:  { fill: "#b91c1c", trim: "#fb7185" },
  spider_man:     { fill: "#dc2626", trim: "#1d4ed8" },
  black_panther:  { fill: "#18181b", trim: "#a855f7" },
  iron_man:       { fill: "#b91c1c", trim: "#facc15" },
  captain_america:{ fill: "#1d4ed8", trim: "#dc2626" },
  storm:          { fill: "#e2e8f0", trim: "#eab308" },
  professor_x:    { fill: "#ca8a04", trim: "#1e3a8a" },
  cyclops:        { fill: "#1e3a8a", trim: "#ef4444" },
  jean_grey:      { fill: "#15803d", trim: "#facc15" },
  rogue:          { fill: "#16a34a", trim: "#facc15" },
  wolverine:      { fill: "#eab308", trim: "#1d4ed8" },

  billy_batson:   { fill: "#dc2626", trim: "#facc15" },
  shazam:         { fill: "#dc2626", trim: "#fde047" },
  ronnie_raymond: { fill: "#ea580c", trim: "#facc15" },
  firestorm:      { fill: "#dc2626", trim: "#facc15" },
  raven:          { fill: "#4c1d95", trim: "#c084fc" },
  zatanna:        { fill: "#18181b", trim: "#f8fafc" },
  flash:          { fill: "#dc2626", trim: "#facc15" },
  static_shock:   { fill: "#1e3a8a", trim: "#facc15" },
  superman:       { fill: "#1d4ed8", trim: "#dc2626" },
  aquaman:        { fill: "#ea580c", trim: "#15803d" },
  wonder_woman:   { fill: "#b91c1c", trim: "#facc15" },
  batman:         { fill: "#27272a", trim: "#facc15" },
  nightwing:      { fill: "#18181b", trim: "#0ea5e9" },
  red_robin:      { fill: "#991b1b", trim: "#facc15" },
  damian_wayne:   { fill: "#b91c1c", trim: "#15803d" },
  red_hood:       { fill: "#991b1b", trim: "#a1a1aa" },
};

const ABILITY_DESCRIPTIONS = {
  transform_queen: "Transforms into full Queen-movement upon reaching the back rank.",
  color_shift: "Once per game: Step 1 square left or right to switch square colors.",
  zc_leap: "Once per game: Leap in an extended Z/C-shape (+1 vertical step beyond a standard L).",
  shield: "Once per game: Cast an invulnerable shield around self until your next turn.",
  pawn_pull: "Once per game: Relocate any friendly pawn to an empty square adjacent to this Queen.",
  respawn: "Once per game: Respawn a captured ally rank onto an empty square adjacent to this King.",
  none: "Normal chess piece (ability already used or respawned hero).",
};

function buildChessPieceSVG(pieceType, theme) {
  const { fill, trim } = theme;
  const shapes = {
    pawn: `
      <circle cx="50" cy="27" r="13.5" fill="${fill}"/>
      <path d="M35 44 H65 L61 50 H39 Z" fill="${trim}"/>
      <path d="M37 50 C34 62, 28 70, 22 77 H78 C72 70, 66 62, 63 50 Z" fill="${fill}"/>
      <rect x="18" y="79" width="64" height="11" rx="2" fill="${fill}"/>
    `,
    rook: `
      <path d="M24 16 H34 V23 H45 V16 H55 V23 H66 V16 H76 V31 L68 37 V65 L75 74 H25 L32 65 V37 L24 31 Z" fill="${fill}"/>
      <path d="M33 67 H67 L70 72 H30 Z" fill="${trim}"/>
      <rect x="19" y="77" width="62" height="12" rx="2" fill="${fill}"/>
    `,
    knight: `
      <path d="M28 76 C28 56, 31 38, 45 24 L41 14 L54 19 C66 21, 74 30, 73 45 C72 52, 65 55, 58 51 C59 60, 67 68, 72 76 Z" fill="${fill}"/>
      <path d="M55 21 C64 25, 68 34, 66 47" stroke="${trim}" stroke-width="3.2" fill="none" stroke-linecap="round"/>
      <circle cx="46" cy="31" r="2.6" fill="${trim}"/>
      <rect x="19" y="78" width="62" height="11" rx="2" fill="${fill}"/>
    `,
    bishop: `
      <circle cx="50" cy="14" r="5" fill="${fill}"/>
      <path d="M50 20 C35 29, 32 45, 38 56 L27 74 H73 L62 56 C68 45, 65 29, 50 20 Z" fill="${fill}"/>
      <path d="M50 28 V42 M43 35 H57" stroke="${trim}" stroke-width="3.6" stroke-linecap="round"/>
      <path d="M34 66 H66" stroke="${trim}" stroke-width="3" stroke-linecap="round"/>
      <rect x="19" y="77" width="62" height="12" rx="2" fill="${fill}"/>
    `,
    queen: `
      <circle cx="20" cy="24" r="4.2" fill="${fill}"/>
      <circle cx="35" cy="18" r="4.2" fill="${fill}"/>
      <circle cx="50" cy="15" r="4.5" fill="${fill}"/>
      <circle cx="65" cy="18" r="4.2" fill="${fill}"/>
      <circle cx="80" cy="24" r="4.2" fill="${fill}"/>
      <path d="M20 28 L29 74 H71 L80 28 L63 45 L50 20 L37 45 Z" fill="${fill}"/>
      <path d="M31 63 H69 M30 69 H70" stroke="${trim}" stroke-width="2.8" stroke-linecap="round"/>
      <rect x="19" y="77" width="62" height="12" rx="2" fill="${fill}"/>
    `,
    king: `
      <path d="M50 8 V21 M43 14.5 H57" stroke="${fill}" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M46 22 H54 L51 32 C61 24, 75 27, 75 40 C75 50, 66 56, 65 74 H35 C34 56, 25 50, 25 40 C25 27, 39 24, 49 32 Z" fill="${fill}"/>
      <path d="M36 62 H64 M35 68 H65" stroke="${trim}" stroke-width="2.8" stroke-linecap="round"/>
      <rect x="19" y="77" width="62" height="12" rx="2" fill="${fill}"/>
    `,
  };
  return `<svg viewBox="0 0 100 100" aria-hidden="true">${shapes[pieceType] || shapes.pawn}</svg>`;
}

async function parseResponseSafe(res) {
  const raw = await res.text();
  try {
    return JSON.parse(raw);
  } catch {
    return { detail: raw || `HTTP ${res.status}` };
  }
}

async function fetchWithTimeout(url, options = {}, timeoutMs = 5000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: controller.signal });
  } finally {
    clearTimeout(timer);
  }
}

async function runAiTurn(token) {
  if (!state || token !== gameToken) return;
  if (state.status !== "playing" || state.turn_side === state.player_side) {
    state.ai_thinking = false;
    isAiTurnActive = false;
    isSubmitting = false;
    render();
    return;
  }

  isAiTurnActive = true;
  isSubmitting = true;
  state.ai_thinking = true;
  render();

  try {
    const res = await fetchWithTimeout(
      `${API_BASE}/api/game/ai-turn`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ game_id: state.game_id }),
      },
      5000
    );
    if (token !== gameToken) return;
    const data = await parseResponseSafe(res);
    if (res.ok) {
      state = data;
      state.ai_thinking = false;
      selectedPieceId = null;
      highlightedTargets.clear();
      appendEvents(state.events || []);
    } else {
      state.ai_thinking = false;
      warningBannerEl.textContent = data.detail || "AI error — click New Game";
      warningBannerEl.className = "status-pill warning-badge mistake";
    }
  } catch (err) {
    if (token === gameToken && state) {
      state.ai_thinking = false;
      const msg = err.name === "AbortError" ? "AI timed out — try again or New Game" : `AI network error: ${err.message}`;
      warningBannerEl.textContent = msg;
      warningBannerEl.className = "status-pill warning-badge mistake";
    }
  } finally {
    if (token === gameToken) {
      isAiTurnActive = false;
      isSubmitting = false;
      if (state) state.ai_thinking = false;
      render();
    }
  }
}

async function startNewGame() {
  const token = ++gameToken;
  isAiTurnActive = false;
  isSubmitting = true;
  selectedPieceId = null;
  highlightedTargets.clear();
  render();

  try {
    const playerSide = document.getElementById("sideSelect").value;
    const difficulty = document.getElementById("difficultySelect").value;

    const res = await fetchWithTimeout(
      `${API_BASE}/api/game/new`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ player_side: playerSide, difficulty }),
      },
      5000
    );
    if (token !== gameToken) return;
    const data = await parseResponseSafe(res);
    if (res.ok) {
      state = data;
      eventLogEl.innerHTML = "";
      appendEvents(state.events || []);
      render();
    } else {
      warningBannerEl.textContent = data.detail || "Failed to start game";
      warningBannerEl.className = "status-pill warning-badge mistake";
    }
  } catch (err) {
    if (token === gameToken) {
      warningBannerEl.textContent = err.name === "AbortError" ? "Server timed out" : `Server error: ${err.message}`;
      warningBannerEl.className = "status-pill warning-badge mistake";
    }
  } finally {
    if (token === gameToken) {
      isSubmitting = false;
      render();
    }
  }

  if (token === gameToken && state && state.status === "playing" && state.turn_side !== state.player_side) {
    await runAiTurn(token);
  }
}

async function submitAction(action) {
  if (!state || state.status !== "playing" || isSubmitting || isAiTurnActive) return;
  if (state.turn_side !== state.player_side) return;

  const token = gameToken;
  isSubmitting = true;
  render();

  try {
    const cleanAction = {
      kind: action.kind,
      actor_id: action.actor_id,
      from_pos: action.from_pos ? [...action.from_pos] : null,
      to_pos: action.to_pos ? [...action.to_pos] : null,
      spawn_rank: action.spawn_rank ?? null,
    };

    const res = await fetchWithTimeout(
      `${API_BASE}/api/game/act`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ game_id: state.game_id, action: cleanAction }),
      },
      5000
    );
    if (token !== gameToken) return;
    const data = await parseResponseSafe(res);
    if (!res.ok) {
      warningBannerEl.textContent = data.detail || "Action rejected";
      warningBannerEl.className = "status-pill warning-badge mistake";
      return;
    }

    state = data;
    selectedPieceId = null;
    highlightedTargets.clear();
    appendEvents(state.events || []);
    render();
  } catch (err) {
    if (token === gameToken) {
      warningBannerEl.textContent = err.name === "AbortError" ? "Move timed out — click again" : `Move error: ${err.message}`;
      warningBannerEl.className = "status-pill warning-badge mistake";
    }
  } finally {
    if (token === gameToken) {
      isSubmitting = false;
      if (state) state.ai_thinking = false;
      render();
    }
  }

  if (token === gameToken && state && state.status === "playing" && state.turn_side !== state.player_side) {
    await runAiTurn(token);
  }
}

function appendEvents(events) {
  for (const text of events) {
    const li = document.createElement("li");
    li.textContent = text;
    eventLogEl.prepend(li);
  }
}

function findPieceById(pieceId) {
  if (!state || !state.board) return null;
  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      const p = state.board[r][c];
      if (p && p.id === pieceId) return { pos: [r, c], piece: p };
    }
  }
  return null;
}

function selectPiece(pieceId) {
  selectedPieceId = pieceId;
  highlightedTargets.clear();

  const found = findPieceById(pieceId);
  if (!found) {
    render();
    return;
  }

  const pieceActions = (state.legal_actions || []).filter((a) => a.actor_id === pieceId);
  for (const act of pieceActions) {
    if (act.to_pos && act.kind !== "pawn_pull") {
      highlightedTargets.set(`${act.to_pos[0]},${act.to_pos[1]}`, act);
    }
  }
  render();
}

function showTooltip(event, piece) {
  const hasPower = !piece.ability_used && piece.ability_name !== "none";
  const powerState = piece.is_promoted
    ? "Promoted Queen"
    : hasPower
    ? "1x Ability Ready"
    : "Normal Piece (Ability Used)";

  const desc = piece.is_promoted
    ? "Promoted pawn moving with full Queen power."
    : ABILITY_DESCRIPTIONS[hasPower ? piece.ability_name : "none"];

  tooltipEl.innerHTML = `
    <div class="tt-title">${piece.name}</div>
    <div class="tt-sub">${piece.side.toUpperCase()} • ${piece.piece_type.toUpperCase()} • ${powerState}</div>
    <div class="tt-power">${desc}</div>
  `;
  tooltipEl.classList.remove("hidden");
  moveTooltip(event);
}

function moveTooltip(event) {
  const pad = 14;
  let left = event.clientX + pad;
  let top = event.clientY + pad;
  if (left + 250 > window.innerWidth) left = event.clientX - 254;
  if (top + 130 > window.innerHeight) top = event.clientY - 134;
  tooltipEl.style.left = `${left}px`;
  tooltipEl.style.top = `${top}px`;
}

function hideTooltip() {
  tooltipEl.classList.add("hidden");
}

function renderStatusAndAbilityBar() {
  if (!state) return;

  if (state.status === "checkmate") {
    turnBannerEl.textContent = `Checkmate — ${state.winner.toUpperCase()} Wins!`;
  } else if (state.status === "stalemate") {
    turnBannerEl.textContent = "Stalemate — Draw!";
  } else {
    const checkSuffix = state.in_check ? " (CHECK!)" : "";
    turnBannerEl.textContent = `Turn: ${state.turn_side.toUpperCase()}${checkSuffix}`;
  }

  const busy = isSubmitting || isAiTurnActive || Boolean(state.ai_thinking);
  if (busy) {
    thinkingBadgeEl.lastChild.textContent = isAiTurnActive || state.ai_thinking ? " AI Thinking..." : " Moving...";
    thinkingBadgeEl.classList.remove("hidden");
  } else {
    thinkingBadgeEl.classList.add("hidden");
  }

  warningBannerEl.className = "status-pill warning-badge";
  if (state.warning) {
    warningBannerEl.textContent = state.warning.message;
    warningBannerEl.classList.add(state.warning.level);
  } else {
    warningBannerEl.textContent = state.status === "playing" ? "No warnings" : "Match complete";
  }

  abilityBarEl.innerHTML = "";
  if (!selectedPieceId || busy) {
    abilityBarEl.classList.add("hidden");
    return;
  }

  const pieceActions = (state.legal_actions || []).filter((a) => a.actor_id === selectedPieceId);

  const shieldAct = pieceActions.find((a) => a.kind === "shield");
  if (shieldAct) {
    const btn = document.createElement("button");
    btn.className = "ability-btn";
    btn.textContent = "Activate Shield (1x/game)";
    btn.onclick = () => submitAction(shieldAct);
    abilityBarEl.appendChild(btn);
  }

  const pullActions = pieceActions.filter((a) => a.kind === "pawn_pull");
  for (const act of pullActions) {
    const src = state.board[act.from_pos[0]][act.from_pos[1]];
    const btn = document.createElement("button");
    btn.className = "ability-btn";
    btn.textContent = `Pull ${src ? src.name : "Pawn"} → (${act.to_pos[0] + 1}, ${act.to_pos[1] + 1})`;
    btn.onclick = () => submitAction(act);
    abilityBarEl.appendChild(btn);
  }

  const respawnActions = pieceActions.filter((a) => a.kind === "respawn");
  for (const act of respawnActions) {
    const btn = document.createElement("button");
    btn.className = "ability-btn";
    btn.textContent = `Respawn ${act.spawn_rank.toUpperCase()} at (${act.to_pos[0] + 1}, ${act.to_pos[1] + 1})`;
    btn.onclick = () => submitAction(act);
    abilityBarEl.appendChild(btn);
  }

  if (abilityBarEl.children.length > 0) {
    abilityBarEl.classList.remove("hidden");
  } else {
    abilityBarEl.classList.add("hidden");
  }
}

function renderBoard() {
  boardEl.innerHTML = "";
  if (!state) return;

  const isPlayerTurn =
    state.status === "playing" &&
    state.turn_side === state.player_side &&
    !state.ai_thinking &&
    !isAiTurnActive &&
    !isSubmitting;
  const flipBoard = state.player_side === "dc";

  for (let viewR = 0; viewR < 8; viewR++) {
    for (let viewC = 0; viewC < 8; viewC++) {
      const r = flipBoard ? 7 - viewR : viewR;
      const c = flipBoard ? 7 - viewC : viewC;

      const sq = document.createElement("div");
      const isLight = (r + c) % 2 === 0;
      sq.className = `square ${isLight ? "light" : "dark"}`;

      const piece = state.board[r][c];
      if (piece) sq.classList.add("has-piece");

      const key = `${r},${c}`;
      const targetAct = highlightedTargets.get(key);
      if (targetAct) {
        sq.classList.add(targetAct.kind === "move" ? "target-move" : "target-ability");
      }

      if (piece) {
        if (piece.id === selectedPieceId) {
          sq.classList.add("selected");
        }

        const tileImg = document.createElement("img");
        tileImg.className = "tile-emblem";
        tileImg.src = piece.emblem_url;
        tileImg.alt = "";
        sq.appendChild(tileImg);

        const pieceWrap = document.createElement("div");
        pieceWrap.className = `chess-piece${piece.is_shielded ? " shielded" : ""}`;

        const theme = HERO_THEMES[piece.emblem_key] || {
          fill: piece.side === "marvel" ? "#b91c1c" : "#1d4ed8",
          trim: "#facc15",
        };
        pieceWrap.innerHTML = buildChessPieceSVG(piece.piece_type, theme);

        pieceWrap.addEventListener("mouseenter", (e) => showTooltip(e, piece));
        pieceWrap.addEventListener("mousemove", moveTooltip);
        pieceWrap.addEventListener("mouseleave", hideTooltip);

        sq.appendChild(pieceWrap);
      }

      sq.onclick = () => {
        if (!isPlayerTurn) return;
        if (targetAct) {
          hideTooltip();
          submitAction(targetAct);
          return;
        }
        if (piece && piece.side === state.player_side) {
          selectPiece(piece.id);
        } else {
          selectedPieceId = null;
          highlightedTargets.clear();
          render();
        }
      };

      boardEl.appendChild(sq);
    }
  }
}

function render() {
  renderBoard();
  renderStatusAndAbilityBar();
}

document.getElementById("newGameBtn").addEventListener("click", startNewGame);
document.getElementById("sideSelect").addEventListener("change", startNewGame);
document.getElementById("toggleLogBtn").addEventListener("click", () => {
  logDrawerEl.classList.toggle("open");
});
document.getElementById("closeLogBtn").addEventListener("click", () => {
  logDrawerEl.classList.remove("open");
});

startNewGame();