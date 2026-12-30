# Subbuteo Simulator Rules and Technical Reference

This is the project's self-contained, canonical rules reference. It states
decided rules and the current implementation status. Open questions are kept
in [AI_QUERIES.md](AI_QUERIES.md), not here.

The simulator was rebuilt on a new physics engine in December 2026. The version
before that is kept in `archive/original/`, with its own copy of these rules.

# Subbuteo game

Subbuteo is a tabletop game that recreates association football with miniature
player figures, a ball, goals, and a playing surface. Participants flick their
figures with a finger to strike the ball, pass, defend, and try to score more
goals than the opposing side. A goalkeeper is controlled separately on a rod.

This simulator models that game with two AI-controlled teams. Each AI player
chooses actions for its field pieces and goalkeeper; the pieces are the
physical figures on the pitch, not the AI players themselves. The simulation
focuses on flicks, ball and piece movement, possession, defensive responses,
and scoring, with its own explicitly stated rules where it differs from
traditional tabletop play.

## Match at a glance

- **View:** 2D, top-down.
- **Teams:** One goalkeeper plus 4, 5, or 10 field figures (5-, 6-, or
  11-a-side).
- **Duration:** Two 15-minute halves in real time. The clock runs throughout:
  while pieces and the ball move, while the AI players decide, during the
  0.10-second response window, and during pauses between flicks.
- **Time up:** When the clock reaches the end of a half (15:00 or 30:00),
  it stops there and no new flick or block-flick starts. Anything still
  moving plays out until it comes to rest, as a natural finish, but nothing
  that happens meanwhile counts: a ball that goes in is not a goal. A
  dummy goalkeeper flick that has not started (its dummy still sliding
  in, see [Goalkeeper](#goalkeeper)) is not played; the dummy goes back
  to rest. Then it is half time or full time.
- **Turn cycle:** The attacking player flicks and physics resolves until the
  attack settles. The defending player then has a 0.10-second response window
  to move one field piece with a block-flick. If the defender does not move a
  piece, play continues without a block-flick.
- **Possession:** An attacking foul, a missed attacking flick, or the ball
  contacting a defending field piece or goalkeeper changes possession. An
  illegal defensive block-flick instead resets all attacking field-piece
  touch counts and returns play to the attacker.
- **No limit on an attack:** An attack has no maximum number of flicks; it
  continues until possession changes or a goal is scored. There is no option
  to give up: a player always makes a move.

## Project dictionary

Use these terms consistently in project discussions, documentation, and code:

| Term | Meaning |
|---|---|
| **Player** | An AI-controlled decision-maker responsible for one team's pieces. A player is not a physical figure on the pitch. |
| **Team** | One AI player and that player's goalkeeper and field pieces. |
| **Player piece** | An individual field figure controlled by a player and moved by flicking. Also called a **figure** in these rules. |
| **Goalkeeper piece** | The team's goalkeeper, controlled on a rod; distinct from a flicked player piece. |
| **Game piece** | A player piece or goalkeeper piece. Use this broader term when a rule applies to both. |
| **Attacking player / defending player** | The AI player currently in possession / the opposing AI player responding defensively. |
| **Attacking piece / defending piece** | A player piece belonging to the attacking / defending player. Use **attacking figure** or **defending figure** only as synonyms for these pieces, never for the AI player. |
| **Flick** | An impulse action taken by a player piece to contact or move the ball. A defensive block-flick is a separate defensive positioning action. |
| **Possession** | The team's right to make the next attacking flick, subject to the turn and foul rules. |
| **Shooting area** | The region strictly inside the 280 mm shooting line at the target goal. Shot eligibility is evaluated from the ball center when the flick begins. |
| **Penalty area (18-yard box)** | The larger marked area in front of the goal. Goal-line possession transfers occur only within the overlapping goal-line spans of this area and the goal area. |
| **Goal area (6-yard box)** | The smaller marked area inside the penalty area. The ball must contact the goal-line span within both areas for possession to transfer. |
| **Bank pass** | A pass that deliberately rebounds off a boundary wall on its way to a teammate. There are no deliberate bank shots on goal. |
| **Goal mouth** | The opening between the goalposts; the only opening in the pitch perimeter. |

## Pitch and physical specifications

| Specification | Value |
|---|---:|
| Default playing-area length × width (touchlines × goal-lines) | 1,200 × 800 mm |
| Playing-area length (touchlines) | 900–1,400 mm |
| Playing-area width (goal-lines) | 600–1,000 mm |
| Playing-area width relative to length | At least 300 mm less than its length |
| Playing-area shape and division | Rectangular; a centre line divides it into two equal halves |
| Shooting-area depth at each end | 280 mm |
| Penalty-area width × depth (default render) | 390 × 150 mm |
| Goal-area width × depth | 240 × 60 mm |
| Goal width × depth × height | 120 × 60 × 40 mm |
| Goalposts | Round, 4 mm thick, fronts level with the goal line |
| Center-circle radius | 120 mm |
| Penalty-spot distance from goal line (default render) | 90 mm |
| Ball radius | 11 mm |
| Ball weight | 1.5 g |
| How quickly the rolling ball slows | 450 mm/s² |
| Player-piece base (OO scale, 1:76) | 18.5 mm diameter (9.25 mm radius) |
| Player-piece weight | 2.1 g |
| How quickly a sliding player piece slows | 1,200 mm/s² |
| Goalkeeper footprint (width across × thickness along the pitch) | 21 × 8 mm rectangle |
| Side-wall coefficient of restitution | 0.65 recommended |

The player-piece base is described as concave/rounded, allowing sliding,
spinning, and curling trajectories. The current simulator uses its existing
friction model; spin and curling are future enhancements and are not currently
simulated. These are qualitative physical specifications; no additional
profile dimensions or spin parameters are defined.

The weights come from the 1995 FISTF rules, which allow a figure of 1.4 to 2.8 g
and give the ball 1.5 g. A ball that hits a resting player piece nudges it: about
8 mm in a typical hit, and over 100 mm in a very hard one. Nothing moves the
goalkeeper, because it is held on its rod.

For collision calculations, model the ball and field player pieces as circles
using their specified radii. Model the goalkeeper with a rectangular footprint,
not a circle: 21 mm wide across the pitch and 8 mm thick along the pitch
length. The collision footprint is the same size as the rendered goalkeeper,
so the ball hits exactly what is drawn.

### Coordinates

Use normalized pitch coordinates. For the reference orientation, `X = 0` is
the team's own goal line, `X = 1` is the opponent's goal line, and `Y` runs
across the width from `0` to `1`.

- Own goal center: `(0, 0.5)`
- Center spot/circle: `(0.5, 0.5)`
- Opponent goal center: `(1, 0.5)`
- The opponent's shooting area is the final 280 mm of the pitch. If `L` is
  the playing-area length in millimeters, its normalized boundary is
  `X = 1 - 280 / L`. Reverse the X direction when evaluating the other team.
- Changing ends at half time does not change a team's reference
  orientation: `X = 0` is always the goal that team defends in the current
  half.

Convert normalized coordinates to pixels only at the rendering boundary.

### Pitch rendering design standard

The following is the visual gold standard for the Pygame pitch preview. Treat
these choices as intentional design requirements when recreating the pitch;
they are presentation guidance, not additional gameplay rules.

- **Default view:** A resizable 1,280 × 900 pixel window, with a 640 × 480
  pixel minimum. Center the board and preserve the 1,200:800 playing-area
  aspect ratio. Scale the board uniformly to fit inside a 24-pixel window
  margin.
- **Board and frame:** Surround the playing area with an 80 mm-wide,
  solid dark-green frame (`RGB 7, 82, 43`). Give the board corners a subtle
  radius of one fifth of the frame width. Do not draw a contrasting outline
  around the frame. Leave a dark charcoal-green background (`RGB 19, 31, 25`)
  outside the board.
- **Turf:** Use 12 alternating, full-width lengthwise bands. Start with light
  green (`RGB 27, 145, 75`) at the left goal line, alternating with dark
  green (`RGB 19, 126, 64`). Divide each 280 mm shooting area into three
  equal bands and the 640 mm middle section into six equal bands. This makes
  both shooting lines, at 280 mm and 920 mm, coincide with color boundaries.
  Compute band positions from the playing-area dimensions so the pattern
  scales with the pitch.
- **Markings:** Use a warm off-white (`RGB 242, 245, 229`) for all markings.
  Scale their width as 2.5 mm, with a minimum of 2 pixels. Draw the touchlines
  and goal lines, centered goal openings, halfway line, center circle and
  spot, both shooting lines, and the penalty and goal areas using their
  specified physical dimensions above. Use a 6 mm radius for the center spot
  and both penalty spots. Place each penalty spot 90 mm from its goal line,
  centered between the touchlines.
- **Corner arcs:** Do not draw corner arcs in the current Pygame pitch preview.
- **Goals:** Show each goal outside its goal line as a centered, dashed
  120 × 60 mm outline. Use dashes 8 mm long with 5 mm gaps, with minimum
  lengths of 3 and 2 pixels respectively. The 80 mm frame should contain the
  entire 60 mm goal depth and leave 20 mm of frame behind it.
- **Layering:** Draw the background, solid frame, alternating turf, and then
  pitch and goal markings, in that order. Do not add player pieces, a ball,
  logos, labels, or other decoration to the empty design preview.

### Score bug rendering standard

The score bug is a separate match UI element, not part of the empty pitch
design preview. Use these visual requirements when displaying match
information over the pitch:

- **Placement:** Center the score bug horizontally over the pitch, in the
  board's upper frame. Place a separate match-timer pill on the same row at
  the upper left; align its left edge with the pitch's top-left corner.
- **Score pill:** Use a compact white rounded pill with dark-green score
  numerals. Center the complete score-and-separator group inside the pill.
- **Team indicators:** Place each team's circular piece-color badge outside
  the corresponding end of the score pill, with the team name farther
  outward. Use each team's configured piece color for its badge.
- **Timer pill:** Match the score pill's white fill, rounded shape, height,
  and dark-green numerals. Show time as `MM:SS`; keep numeric cells
  fixed-width/tabular so changing digits do not shift the layout. The design
  preview may show a static `15:00`; in a match view, display the time from
  match state. The match timer counts up through the whole match, as on a
  football broadcast: `00:00` to `15:00` in the first half and `15:00` to
  `30:00` in the second. It holds at `15:00` or `30:00` while play runs out
  after time is up.
- **Typography:** Use Barlow Black for score and timer numerals and Barlow
  Condensed Medium for team labels. Team labels should be prominent but
  subordinate to the score numerals. Use the bundled fonts in `assets/fonts/`.
- **Sizing:** Use a score-bug row height of up to 38 pixels, reduced as needed
  to fit the board frame while preserving clear spacing and alignment.
- **Touch indicator:** While a team is in possession, show a small tab
  centred just under the score pill: dark green (`RGB 7, 82, 43`), with
  no outline. At the end of the tab nearest the team in possession (left
  for the home team, whose name is on the left of the score bug; right
  for the away team) draw a yellow (`RGB 255, 205, 63`) possession
  triangle pointing toward that team. Beside it draw three
  circular pips with a thin white outline showing how many touches the
  piece in play (the piece ringed on the pitch) has left: all three lit
  yellow before its first touch, and one fewer after each touch, the pip
  farthest from the triangle emptying first (an empty pip is dark green,
  `RGB 32, 74, 52`). When the ball reaches a teammate, the indicator
  refills to three for the new piece. The middle pip sits on the pitch's
  halfway line (the centre of the score bug) and the tab keeps the same
  size and place for both teams, so on a change of possession nothing
  moves but the triangle, which swaps ends. Scale the tab with the score-bug
  row height. Do not show it at half time or full time. It must not
  widen the score-bug row, so it never meets the timer pill at small
  window sizes. Leave a small gap (3 pixels) between the score pill and
  the tab so they never overlap. At the smallest window sizes the frame
  is too shallow for it, and the tab overlaps the top of the pitch; its
  dark-green fill keeps it readable there.
- **Integration:** Keep score-bug drawing in the reusable `sim_scorebug.py`
  module, separate from match rules and state. The match view should render
  the pitch first, then call this module with scores, team names and colors,
  and remaining match time from match state, and the team in possession
  and its touches left for the touch indicator. Keep `demo_scorebug.py`
  as a standalone visual preview, not the match implementation.

### Match statistics rendering standard

Each team's statistics are a separate match UI element. They never cover or
shrink the pitch during play.

- **What is shown, top to bottom:** possession, shots, saves, passes, flicks,
  missed flicks, blocks and fouls (counted as described under "Match view" in
  the implementation status).
- **Possession:** Change the figure only once a minute on the match clock, and at
  the end of each half, because one that moves all the time is distracting. Show a
  dash until the first minute is up.
- **Side panels:** In a window wide enough for them, draw one panel beside
  the board for each team, home on the left and away on the right in both
  halves, as on the score bug. Each is a rounded dark-green panel
  (`RGB 7, 82, 43`), level with the top of the pitch, with the team's badge
  and name, the player's name in smaller, dimmer text (`RGB 140, 160, 148`) under
  it, a yellow line (`RGB 255, 205, 63`), then a row for each statistic:
  the label on the left and the figure in yellow on the right. If either side
  has less than 192 pixels clear beside the board, draw neither panel.
- **Table:** At any window size, show the same statistics on the half-time
  and full-time panels, between the score and the buttons, with home's figures
  on the left, the labels in the middle and away's figures on the right.
- **Typography:** Use Barlow Condensed Medium. Align the figures so that
  nothing else moves when one changes.
- **Player names:** Show "Player name" for both teams until players have names.
- **Integration:** Keep the drawing in `sim_stats_panel.py` and the counting
  in the headless `sim_stats.py`.

### Match setup piece rendering standard

The match setup is a separate view from the empty pitch design preview. Use
these visual specifications when rendering its pieces; they are presentation
guidance and do not change the nominal physical player-piece base dimensions
or gameplay rules.

- **Player pieces:** Render each as a flat, circular, two-color disc with no
  number, dot, head, or other internal marking. The outer diameter is 21 mm,
  using the visual allowance shown by the demo; the solid center disc is
  16 mm in diameter. The remaining 2.5 mm radial width is a continuous,
  contrasting border, for 21 mm total diameter.
- **Team colors:** Derive each team's center and border colors from that
  team's configured colors; do not treat the demo palette as a fixed team
  color requirement. The current demo uses a blue center (`RGB 57, 126, 224`)
  with a white border (`RGB 245, 245, 245`) for one team, and a red center
  (`RGB 218, 74, 62`) with a black border (`RGB 20, 20, 20`) for the other.
  Keep both regions flat and solid, and use the teams' configured palette
  instead of these example RGB values in other matches.
- **Goalkeepers:** Distinguish each goalkeeper with a rectangular disc using
  its team's same center and border colors. In the current top-down view, use
  an 8 mm thickness along the pitch length and a 21 mm width across the pitch.
  Inset the center color by 2.5 mm on each edge where space permits, matching
  the player-piece border. This 8 mm thickness was chosen over the 6 mm
  reference thickness so the goalkeeper shows clearly on screen, and the
  collision footprint uses the same 8 mm (see "Pitch and physical
  specifications"). For the demo setup, center
  each goalkeeper 22 mm inward from its own goal line.
- **Dummy goalkeepers (match view):** Draw each team's dummy goalkeeper
  as a flat 21 mm two-color disc in that team's colors, like a player
  piece, with a thin ring to mark it as the goalkeeper's. It rests in
  the frame beside its own goal, clear of the dashed goal outline,
  throughout the match, as on a real table. When it plays the ball out
  (see [Goalkeeper](#goalkeeper)) it slides to its place behind the
  ball (in the net, or in the frame beside it), in about half a second on the match clock, and slides
  back once play has stopped. The empty pitch design preview does not
  show it.
- **Goalposts (match view):** Draw the four round posts to scale at the front
  corners of the goals, at least 2 pixels in radius, with the opening always
  at its true width. The empty pitch design preview does not show them.
- **Scaling:** Convert all piece dimensions from millimeters using the same
  uniform pitch scale; render in screen pixels only at the drawing boundary.

## Boundaries and ball-out behavior

- **Perimeter:** All pitch boundary lines behave as solid rebound walls with
  the same recommended coefficient of restitution, `0.65`.
- **Player pieces and the net:** For player pieces, each goal line is a wall
  along its full width, including the goal mouth. Player pieces never enter
  the net; only the ball can.
- **Touchlines:** The ball rebounds and stays in play; a touchline rebound
  does not change possession.
- **Goal lines:** The ball rebounds when it contacts either goal line. If the
  ball's center projects onto the goal-line spans within both the penalty area
  and goal area at contact, possession transfers to the defending player (a
  goal-kick outcome in this simulation). If its projection is outside either
  span, the ball rebounds and the attacking player retains possession.
  Outside the goal mouth the goal line holds the ball like a touchline:
  the ball can never rest or roll past it, even when a piece or the
  goalkeeper pushes it there. Being held there is not a contact with the
  goal line and does not change possession; only a ball meeting the line
  on its way toward it does.
- **Goal mouth:** The opening between the goalposts is the only place where
  the ball can cross the goal-line plane into the net without rebounding from
  the goal line. Passing through the goal mouth does not by itself count as a
  goal; see [Goals and shooting](#goals-and-shooting).
- **Goalposts:** A round post stands at each side of the goal mouth. Only the
  ball can touch it. The ball glances off along the true line of contact, so a
  shot can go in off a post. A ball that comes back out off a post counts as
  touching the goal line inside the goal-area span, so possession changes.
- **Ineligible attempt:** A non-own-goal attempt that passes through the goal
  mouth from outside the shooting area enters the net but is not scored. It
  does not rebound from the goal-line plane; in the current simulation it is
  stopped inside the net. Possession transfers to the defending player because
  the goal mouth lies within both the goal-area and penalty-area spans. This is
  a possession change from the current board state, not a traditional
  goal-kick restart.
- **Goal net:** After a valid goal crosses the goal line through the goal
  mouth, the inside sides and back of the net should rebound the ball with
  stronger damping than the pitch perimeter (a lower coefficient of
  restitution than `0.65`). The implemented net coefficient is `0.3`. These
  post-goal rebounds do not undo the goal. A flick scores at most once: a
  ball that rebounds out of the net and goes back in (for example off the
  goalkeeper) is not a second goal.
- Traditional throw-ins, corner-flicks, and free-flicks
  are removed.

## Formations and team setup

Formations are scalable normalized-coordinate templates used for kick-offs
and tactical resets. Positions below are approximate X line-positions.

### Defensive line templates

- **Flat defensive wall (line defence):** Figures are spaced evenly across
  the defensive shooting line at approximately `X = 280 / L`, where `L` is
  the playing-area length in millimeters. For 11-a-side, place 10 field
  figures across `Y = 0.10–0.90`; for 6- or 5-a-side, place 5 or 4 figures
  across approximately `Y = 0.15–0.85`. In modern competitive table
  football this is the standard setup, usually called the **line
  defence** (or "the line"): a dense wall across the pitch that blocks
  clear shooting lanes and forces the attacker to pass precisely through
  the gaps. Used as a kick-off formation, the whole line is moved just
  out of the shooting area (see [Kick-off and restarts](#kick-off-and-restarts)).
- **Forward arrow (wedge):** The central figure is furthest forward at
  approximately `(0.35, 0.50)`; figures step back toward the wings, around
  `X = 0.18`, `Y = 0.10/0.90`.
- **Backward arrow (inverse wedge):** Wingers are forward at approximately
  `X = 0.32`, `Y = 0.10/0.90`, funneling toward a deeper central sweeper at
  `(0.15, 0.50)`.

### Scalable lineup templates

The following are field-figure counts; each team also has one goalkeeper.

| Squad | Formation | Role line positions from own goal (`X`) |
|---|---|---|
| 11-a-side | 4-4-2 (classic flat) | 4 defenders `0.18`, 4 midfielders `0.35`, 2 forwards `0.48` |
| 11-a-side | 4-3-3 (retro wingers) | 4 defenders `0.18`, 3 midfielders `0.33`, 3 forwards `0.48` |
| 11-a-side | W-M (1930s retro) | 3 defenders `0.15`, 2 deep midfielders `0.28`, 2 attacking midfielders `0.38`, 3 forwards `0.48` |
| 6-a-side | 2-2-1 (balanced) | 2 defenders `0.20`, 2 midfielders `0.35`, 1 forward `0.48` |
| 6-a-side | 2-1-2 (attacking) | 2 defenders `0.20`, 1 midfielder `0.35`, 2 forwards `0.48` |
| 6-a-side | 3-1-1 (pyramid/arrow) | 3 defenders `0.18`, 1 midfielder `0.33`, 1 forward `0.48` |
| 5-a-side | 1-2-1 (diamond) | 1 defender `0.18`, 2 midfielders at (`0.33`, `Y = 0.25/0.75`), 1 forward at (`0.48`, `Y = 0.50`) |
| 5-a-side | 2-2 (square/box) | 2 defenders `0.20`, 2 forwards `0.45` |
| 5-a-side | 3-0-1 (park the bus) | 3 defenders `0.16`, 1 forward `0.48` |
| 5-a-side | 4-0 (line defence) | 4 figures in one line at the shooting line, `X = 280 / L`, evenly spread across `Y = 0.15–0.85` (the flat defensive wall above) |

Where a template gives no `Y` positions for a line, space that line's figures
evenly across the pitch width: for `n` figures in a line, place figure `k`
(`k = 1 … n`) at `Y = k / (n + 1)`. For example, two figures sit at
`Y = 0.33/0.67` and four at `Y = 0.2/0.4/0.6/0.8`. Explicit `Y` values in a
template take precedence. This spacing is provisional and will be reviewed in
testing.

Use the active formation template for kick-off placement and possession
resets.

### First full match

The first full match is **5-a-side** (one goalkeeper and four field figures
per team), with both teams in the **4-0 line defence** by default: all four
field figures in one line at the shooting line, at `Y = 0.15`, `0.38`,
`0.62` and `0.85`, in each team's own reference orientation. Because the
shooting line is the edge of the shooting area, the line starts each
kick-off at `X = 0.25`, just outside it (see
[Kick-off and restarts](#kick-off-and-restarts)). The **2-2
(square/box)** formation remains available: defenders at `(0.20, 0.33)`
and `(0.20, 0.67)` (starting kick-offs at `X = 0.25`), forwards at
`(0.45, 0.33)` and `(0.45, 0.67)`. Both teams use the same formation for
now; letting each player choose its formation from the established list
is a later development. This choice is for testing and will be reviewed.

The **demo match** offers the same two formations, chosen before the
match for both teams, with the line defence as the default.

## Turn-taking and possession

### Attacking flicks

- A figure may make up to **three consecutive flicks/touches** of the ball.
- The attacking piece must contact the ball before it contacts any other game
  piece. If it contacts a teammate before the ball, possession transfers to
  the opposing player. After ball contact, collisions with other pieces are
  allowed, subject to the foul rules below.
- The attacking player may switch to another player piece at any time and does
  not need to use all three flicks with one piece. A different player piece
  may take the next flick if it can legally contact the ball, including from
  a diagonal approach.
- **Balanced advance rule (possession first):** prefer controlled flicks and
  nearby passes that keep possession safe. Among legal continuations, rank
  possession safety first: a player piece is left behind the ball for the
  next touch, the ball stops within safe reach of a friendly player piece,
  and no defending piece could block-flick into the gap between the next
  attacking piece and the ball within its strength cap (an "exposed"
  position ranks lower but is not forbidden). Among equally safe options,
  prefer a **controlled** flick: an advance or exploratory flick that sends
  the ball more than **200 mm** (twice the balanced limit) ranks below one
  that does not, unless it scores (passes, setup passes and shots are not
  judged this way). Then prefer more progress, up to a balanced limit of
  **100 mm** per flick, then the lower required flick strength. Progress
  means getting the ball nearer the **centre of the goal mouth**, not only
  further up the pitch, so a flick that brings the ball in from the wing
  counts as much as one straight up it, or more. Progress beyond the
  limit earns nothing extra, and power is never used merely to maximize
  distance. **No slow siege:** getting the ball nearer than **150 mm**
  to the centre of the goal mouth counts as no extra progress, so the
  attack does not inch the ball to the goal line and walk it in.
  Instead, inside the shooting area, among equally safe and controlled
  flicks, prefer the one that leaves **more open goal** from where the
  ball stops: the angle of the goal mouth, as seen from the ball, that no
  piece or goalkeeper blocks (a ball within 60 mm of the goal line counts
  none). This comes before progress. Safe reach is **100 mm** from one of
  the team's own pieces. These figures are a balanced team's: a cautious or
  bold team has its own for safe reach, the 200 mm and the 100 mm (see
  [Risk](#risk)). All are provisional, to be tuned in testing.
- After the third consecutive flick, the ball must touch another friendly
  figure, an opposing figure, or the opposing goalkeeper to reset that
  figure's touch counter. A fourth consecutive flick is not allowed.
- A setup pass may be used on a piece's final flick before switching to
  another piece; that final flick need not be the piece's third touch. Use it
  to clear the flicking piece from the ball's path and create a route for the
  next piece, especially when an ordinary forward pass is not available.
- **Touch 3 decisions:** After two touches, the third move must be one of:
  - A **shot** (if the ball is in the opponent's shooting area with a clear ray to goal)
  - A **direct pass** (a traditional pass to a teammate)
  - A **setup pass** (a short, angled nudge that angles the ball trajectory to create space and moves the flicker out of the way, allowing another player piece a clear, safe next contact without repositioning)
  
  A setup pass counts as a touch by the flicking piece; it does not reset that
  piece's touch counter. Contact between the ball and a different figure ends
  the flicking piece's consecutive-touch sequence. A receiving player piece's
  touch counter is set to zero, so its next flick is touch one.
- An attacking flick that misses the ball changes possession. If the ball
  contacts a defending field piece, whether stationary or moving, or the
  goalkeeper, possession transfers to the defending player. Resolve the
  resulting physical motion before the next attacking flick.
- There is no limit on the number of flicks in one attack.
- **Deliberate step back:** When no forward or sideways flick keeps
  possession safely, the attacker may deliberately move the ball backward,
  provided it leaves the ball where a player piece with touches left has a
  clear, legal next contact. This is the standard fallback, whatever
  the team's style.
- **An aimed pass, not a hoof, on a last touch:** When a piece on its
  last touch has nothing better than an unaimed flick that would send
  the ball more than 200 mm, it plays an aimed long pass instead: the
  ball is aimed to stop just short of a teammate (60 to 150 mm short, on
  the side facing the ball), at the strength that distance needs, so
  the teammate plays it next. The pass is checked like any other flick
  (possession kept, a clear next contact, the defender's reply). It may
  go backward; a controlled flick that keeps the ball is never replaced.
- **Never off the own goalkeeper:** The attacker never plays a flick that
  sends the ball onto its own goalkeeper, even one that would rebound
  safely with perfect aim: a small flick error turns it into an own goal.
  With the ball close to its own goal, it makes a small contact instead,
  moving the ball aside so the next flick can play it away from goal.
- **Last-resort flick:** If no flick keeps possession, but some flick can
  still legally touch the ball (no foul, no own goal and not off its own
  goalkeeper), the attacker
  plays the most useful of them rather than a stuck move: a shot on goal
  first, even one the goalkeeper may save; otherwise a flick that happens
  to keep the ball; otherwise the one that leaves the ball nearest the
  opponent's goal. Possession then changes in the normal way, for example
  when the ball touches a defending piece. This also ends a deadlock in
  which the ball rests boxed in by pieces of both teams and every flick
  would drive it into an opponent.
- **Stuck attacker:** If the attacking player has no flick that can legally
  touch the ball, it does not give up. It makes a block-flick style move with
  one field piece instead, placed to obstruct the opponent's next move. The
  move follows the block-flick constraints below: capped strength, and no
  contact with the ball or an opposing piece. It obstructs only an opponent near
  enough to reach the ball with a full flick (600 mm). If it has no such move to make, it
  brings a piece round to the nearest open spot, one with a clear way to the
  ball, under the same limits, so that a ball neither team can reach does not
  stay where it is. So when the ball runs loose, far from everyone, each team sends
  its closest piece after it. If there is nowhere to go either, because the ball is boxed
  in, a piece beside the ball moves out of the way. Because the attacker did not
  touch the ball, this counts as a missed flick and possession transfers to the
  opposing player in the normal way. The moved piece stays where it ends.
  The exception is a ball at rest inside the attacker's own goal area:
  its goalkeeper plays the ball out instead, if it can (see
  [Goalkeeper](#goalkeeper)). A ball resting behind the attacker's own
  goalkeeper may also be played out by its dummy goalkeeper when the
  attacker has only a fallback flick (see [Goalkeeper](#goalkeeper)).
- **Anticipating the block:** Before a flick that uses up the flicking
  piece's touches (without scoring or reaching a teammate), and before
  any flick that would leave only one attacking piece able to reach the
  ball, the attacker considers the defender's reply: if, after that flick
  and the defender's block-flick, no attacking piece could legally reach
  the ball, the flick ranks with the dead ends, last of all. It is not
  forbidden. This stops a piece advancing ahead of its support into a
  single lane the defender can cut. Every AI player always makes this
  check (up to four times per decision), whatever its ratings, except that a
  bold one sometimes forgets (see [Risk](#risk)).

### Defensive block-flicks

- After the attack settles, the defender may make one block-flick during the
  0.10-second response window, moving one field piece to intercept a shot or
  passing lane. The defender may also choose not to move; play then continues
  normally.
- **Where defending pieces may go:** During play, a defending piece may go
  anywhere on the pitch, including the shooting area and directly in front of
  the goal mouth, but never into the net (see
  [Boundaries and ball-out behavior](#boundaries-and-ball-out-behavior)). The
  formation and scoring-area restrictions apply only at kick-off.
- **Missed blocks:** A team with a Defence rating below 50 sometimes misses its
  chance to block, and play goes on (see [Team ratings](#team-ratings)). Its
  goalkeeper still moves.
- **Always a move otherwise:** The defending player never chooses to skip; it
  makes a block-flick whenever it can. If a piece
  already blocks the route it would protect, it blocks the next most useful
  route with a different piece. If no piece can reach across any route
  this turn, it **closes in**: it makes a legal capped block-flick that
  brings a piece closer to the most useful route (the shot line first),
  so that it can block on a later turn. It does not move only when no
  legal block-flick or closing move exists. Near goal (the ball within
  380 mm of its goal line) the shot line comes before every pass lane:
  if no free piece can block the shot line, a piece guarding a pass
  lane may leave it to block the shot line; otherwise the defender
  closes in on it rather than blocking a pass lane.
- The block-flick action must not cause the defending piece to contact the
  ball or an attacking figure. An illegal block-flick is invalidated: every
  piece and the ball are put back where they were before it, play returns
  to the attacking player, and all attacking field-piece touch counters
  reset to zero.
- **Decision time:** The 0.10-second window is the defending player's time
  to decide. It is not enforced on the AI's planning time; the time is
  measured and reported. (A decision-speed trait was considered and
  dropped, Q136.)
- A legal block-flicked piece stays where its block-flick leaves it for
  subsequent play.
- The block-flick is a real flick, resolved until everything has stopped and
  then checked for legality. The 0.10-second window is the time to decide, not
  the time the movement takes.
- **Strength cap:** The cap depends on the piece's distance from the ball and
  grows with it, so a distant piece may flick harder to get back into play
  while a piece near the ball may only make a small adjustment. Current
  values, still to be tuned in testing: 30% of a full flick within 100 mm
  of the ball, rising to 70% at 400 mm or more. (They were raised from
  20% and 60% after match testing showed that defenders left behind the
  ball could not get back in time.) Near goal (the ball within 380 mm of
  the defended goal line), a block-flick or closing move toward the
  shot line may use **10 points more** (for example 40% instead of 30%
  near the ball); pass-lane moves keep the usual cap. The bonus is
  provisional, to tune.
- **Piece choice:** The defender moves the piece closest to the ball among
  those that can reach a legal blocking position within their cap.

### Fouls

For an attacking foul listed below, possession transfers immediately to the
defending player from the current board state. No free kick/free-flick,
position reset, or touch-count reset is awarded.

1. **Illegal contact:** An attacking figure hits a defender or goalkeeper
   before touching the ball.
2. **Teammate contact:** An attacking figure hits a teammate before touching
   the ball.
3. **Smashing:** An attacking flick displaces two or more defending figures
   in their half, unless it is a shot on goal. A defending figure counts as
   displaced if, once everything has stopped, it is 5 mm or more from where it
   stood when the flick began. A figure that is nudged and comes back to within
   5 mm does not count. The 5 mm threshold is provisional, to be reviewed in
   testing. A flick counts as a shot on goal if the AI player planned it as a
   shot, or if it scores; a flick that only happens to send the ball toward
   goal without scoring does not.

An illegal defensive block-flick is handled differently: it is invalidated,
possession remains with the attacking player, and all attacking field-piece
touch counters reset to zero.

### Flick accuracy

A real player's flick is never perfect, so every real flick is carried out
with a small random error:

- The aim turns by up to **1.5 degrees** either way, and the strength
  changes by up to **4.5%** either way. Most errors are much smaller: the
  error is bell-shaped, with a typical size of about half the limit, and
  never goes past the limit. (Raised from 1 degree and 3% after match
  testing; the attacking AI's choices are unchanged, only the real
  flick varies more.)
- **Close to the ball:** a flick meant to strike the ball (an attacking
  flick, the kick-off, the dummy goalkeeper's flick) is more precise
  when the piece is close to it: within **100 mm** of the ball the aim
  error shrinks in proportion to the distance (at 25 mm it is a quarter
  of the usual error), so a piece right next to the ball rarely misses.
  The strength error is unchanged, and block-flicks keep the full error.
  (Added after match testing showed pieces beside the ball missing it;
  the error is an angle, so a long flick still slips most at the ball.)
- It applies to attacking flicks (the kick-off included), defensive
  block-flicks and closing moves, and a stuck attacker's move. A
  block-flick's strength never exceeds its cap. The goalkeeper's slide is
  exact (it is on a rod, not flicked).
- The AI players plan as if their flicks were perfect; only the real flick
  on the pitch varies. An error can therefore turn a planned flick into a
  miss, a foul, a save, a ball over the goal line, an illegal block-flick
  or a kick-off that falls short, each ruled in the normal way.
- These figures are for an average player. A team's Accuracy rating makes
  its own error smaller or larger (see [Team ratings](#team-ratings)).
- Each match has its own seeded random generator, so the same seed replays
  the same match.

The figures are provisional, to tune in testing.

## Kick-off and restarts

- Kick-off occurs at the start of each half and after every goal.
- **Coin toss:** Before every match, a simulated coin toss decides which
  team kicks off the first half and which end each team attacks in the
  first half. The toss is seeded, so a match can be replayed exactly.
- **Second half:** The team that did not kick off the first half kicks off
  the second half.
- **After a goal:** The team that conceded the goal kicks off.
- **Changing ends:** Teams change ends at half time, so each team attacks
  the other goal in the second half.
- **Unseeded match:** The match with no randomness (see "Replay viewer" in the
  implementation status) skips the coin toss: the home team kicks off the first
  half, attacking left to right as seen on screen. The second-half, after-a-goal
  and changing-ends rules above still apply.
- Place figures in their own halves using the active formation, chosen
  from the established formation list (see
  [Formations and team setup](#formations-and-team-setup)); figures are
  not placed freely. The defending team's figures must remain outside the
  center circle (radius 120 mm).
- At kick-off, goalkeeper pieces may occupy their own team's scoring area
  (shooting area). All field player pieces must be outside both teams'
  scoring areas.
- **Formation spots inside the shooting area:** If a formation template
  places a field piece inside its own team's shooting area (for example
  the 2-2 defenders at `X = 0.20`, 240 mm from their goal line), that piece
  is moved straight up the pitch at kick-off until its center is 20 mm
  beyond the shooting line (300 mm from its goal line, `X = 0.25` on the
  default pitch), keeping its `Y`. Its whole base is then clear of the
  line. The formation templates themselves are unchanged.
- **The kick-off flick** (official FISTF table football rules): the
  kicking player designates one figure, which flicks the stationary ball
  from the center spot **completely over the halfway line into the
  opponent's half**. The ball may not be played backward on the kick-off.
- **The kick-off taker:** the kicking team's formation figure nearest the
  ball. It is placed directly behind the ball, on the line through the
  center spot along the pitch length, with a 2 mm gap between its base
  and the ball, inside the center circle. Only the kicking team's taker
  may be inside the circle.
- **Closing the gap:** the rest of the taker's formation line is spread
  out again with one figure fewer, so no large gap is left. The 4-0 line
  defence becomes a line of three at `Y = 0.15`, `0.50` and `0.85`; in the
  2-2 the remaining forward moves to `Y = 0.50`. Any kicking figure other
  than the taker that would then stand inside the center circle is moved
  straight back toward its own goal until it is 2 mm outside the circle,
  keeping its `Y` (in the 2-2 the remaining forward ends at about
  `X = 0.39`, directly behind the taker). The defending team keeps its
  full formation.
- **A defending figure inside the circle:** if a formation puts one of the
  defending team's figures inside the center circle, that figure is moved
  straight back toward its own goal in the same way, until it is 2 mm
  outside the circle, keeping its `Y`. (Decided in Q112 and not built yet.
  It affects only formations with a middle or lone forward: 4-3-3, W-M,
  2-2-1, 3-1-1, 1-2-1 and 3-0-1.)
- **Completely over the halfway line:** once the kick-off flick has come
  to rest, the whole ball must be in the opponent's half: its center at
  least one ball radius (11 mm) past the halfway line.
- **A failed kick-off:** if the ball does not end wholly in the opponent's
  half, possession passes to the other team from the board as it is, as
  for a missed flick. There is no retake.
- **After the kick-off:** the kick-off flick counts as the taker's first
  touch. Play then continues as normal: the taker or a teammate may play
  the next flick, and the defending player has its block-flick response
  window.
- **The AI on the kick-off:** the kicking player considers only flicks by
  the taker that end with the ball wholly in the opponent's half and keep
  possession, checked by simulation like any other flick.
- A ball contacting a touchline rebounds without changing possession.
- A ball contacting a goal line rebounds. Possession transfers only when
  the ball's center projects onto the goal-line spans within both the penalty
  area and the goal area at contact, except when it scores a valid goal.

## Goals and shooting

- A goal against the opposing team is scored only when the ball is shot from
  completely inside the target's shooting area, within 280 mm of that goal
  line. Judge the **ball's center position when the attacking flick begins**;
  the flicking figure's position does not determine eligibility. The center
  must be strictly inside the shooting area: a ball on the shooting line is
  outside. If `L` is the playing-area length in millimeters, the normalized
  boundary is `X = 1 - 280 / L`. Eligibility is `X > 1 - 280 / L` when
  attacking toward increasing X, and `X < 280 / L` when attacking toward
  decreasing X.
- A non-own-goal shot from outside or on the shooting line cannot score. If
  it passes through the goal mouth, the ball enters the net but is not counted
  as a goal; it does not rebound from the goal-line plane. Possession changes
  as specified under [Boundaries and ball-out behavior](#boundaries-and-ball-out-behavior).
- A ball entering a team's own goal is an own goal and may score from anywhere
  on the pitch, regardless of the shooting-area restriction.

## Goalkeeper

- The goalkeeper is controlled on a rod and operates behind or within the
  goal area. Its footprint is the 21 × 8 mm rectangle under "Pitch and
  physical specifications". It is never flicked and never pushed by
  another body.
- **Saves:** Any ball collision with the goalkeeper counts as a save and a
  touch, and the defending player takes possession (see "Turn-taking and
  possession"). After a save the new attacking player plays on with its
  field pieces from where the ball stopped.
- **The goalkeeper does not play the ball in open play.** It does not
  flick; there is no passing out from the goalkeeper. The one exception
  is playing the ball out of its own goal area (below). Its saves are
  still counted as touches, and contact between the ball and any other
  piece resets the count. With no goalkeeper flicks, the three-touch
  limit has nothing to limit, and there is no rule for a fourth
  consecutive save; the count is kept for the record.
- **Playing the ball out of its own goal area:** If the team in
  possession has no flick that can legally touch the ball (it would
  otherwise make a stuck move) and the ball is at rest inside its own
  goal area, including a ball resting across the goal line in the goal
  mouth or inside the net, its dummy goalkeeper plays the ball out
  instead:
  - **No knock by the rod goalkeeper:** the rod goalkeeper never slides
    into the ball to play it. As in official play, shoving or flicking
    the rod keeper into a stationary ball is a foul, so every play-out
    is made by the dummy goalkeeper. (An earlier sideways knock was
    removed on 2026-12-18 after an expert's review, Q104.)
  - **Dummy goalkeeper flick:** the team's **dummy goalkeeper**, a
    separate circular figure, as on a
    real table, is placed directly behind the ball, behind its own goal
    line: in the net, or beside the net within the goal-area width (in
    the frame, where a real player's dummy would stand). It flicks the
    ball out toward the pitch, at up to full strength (it is the team's
    own move, so the block-flick cap does not apply). It is the only
    figure allowed behind its own goal line, it may touch only the ball,
    and it is removed once everything has stopped. Like any flick it has
    the normal flick error.
  - The dummy's flick must touch the ball, must touch no other piece and
    must not put the ball into the team's own goal. A flick that keeps
    the ball is preferred; if none keeps it, a legal flick is still
    played. A flick that keeps the ball only because it is pinned and
    cannot move is never played: the same flick would follow for ever. It counts as a goalkeeper touch, and the team keeps
    possession; its field pieces then play on. Once it has stopped, it
    is ruled like any flick (for example, a ball that then touches an
    opposing piece or the goal line inside the goal-area span changes
    possession). If no legal move exists, the team makes its stuck move.
  - **A ball behind the goalkeeper:** the dummy may also play out a
    ball at rest between its goalkeeper's front face (26 mm from the
    goal line) and its own goal line, within the goal-area width, even
    when the team has a flick that touches the ball. It does so when
    one of its flicks keeps the ball and leaves a field piece a clear
    next contact, unless the team has a planned field flick (a shot,
    pass, setup pass or advance): it takes the place of fallback flicks
    (exploratory or last-resort flicks), which along the goal line
    often hand the ball over or go in off the flick error. It is not
    used for the kick-off. Only the team whose goal it is may use it.
  - The goalkeeper's normal positioning (below) is unchanged.
- **How it moves:** It slides sideways only, along its rod, with its
  center 22 mm from its goal line. Like a figure on a rod, it stops at
  the posts: its outer edge never goes beyond a post, so its center is
  at most 49.5 mm either side of the goal center (the posts are 60 mm
  out and the goalkeeper is 21 mm wide). It never goes past the
  goal-area line. It slides at a
  fixed speed of about 300 mm/s and must not touch the ball or any piece
  while it slides; if something is in the way it stops short.
- **When it moves:** In every defender response window, the defending
  player positions its goalkeeper as well as making its one field
  block-flick. When the ball is within 380 mm of the goal line (the same
  test as for blocking the shot line), the goalkeeper moves onto the line
  that splits the angle between the ball's lines to the two posts (the
  angle bisector), so that it covers the near post when the ball is close
  in and wide. The posts are taken 49 mm either side of the goal center,
  the span the ball's center can pass through. A ball no deeper than the
  goalkeeper is matched across, as far as the posts allow. Otherwise it returns to the middle of its
  goal. This is to be reviewed in testing. A goalkeeper with a rating below 50
  sometimes stops short of its place (see [Team ratings](#team-ratings)).
- **During a shot:** it slides along its rod toward where the ball will pass,
  starting **0.25 seconds** after the ball is struck, at the same 300 mm/s. It
  never passes a post, and stops short of a piece in its way. If the ball is
  deflected, it reacts to the new course after another 0.25 seconds. That is
  an average goalkeeper; a team's Goalkeeping rating makes its own quicker or
  slower (see [Team ratings](#team-ratings)).
- **What the attack expects:** the attacker plans its shots against an average
  goalkeeper, however quick the real one is. It takes the same shots at any
  goalkeeper and finds out how quick it is by shooting, so a quick goalkeeper
  makes more saves instead of scaring off the shots.
- **When the ball changes hands:** the goalkeeper of the team that lost the
  ball slides into place before the new attackers' first flick. It fits in the
  normal pause, so it takes no match time.

## AI objectives and decision priorities

The match objective is to score more goals than the opposing team. At any
moment, one AI player is the attacker and the opposing AI player is the
defender. These roles switch when possession changes.

### Attacker

The attacking player's primary objective is to score. To do so, it should
preserve possession across turns, advance the ball toward the opponent's goal,
and create a safe opportunity to shoot from the shooting area. It may switch
field pieces at any time. Avoiding fouls and choosing controlled flicks take
priority over maximizing distance.

Apply these priorities in order; a higher priority overrides a lower one.

1. **Score:** If the ball's center is strictly inside the opponent's shooting
   area when the flick begins (`X > 1 - 280 / L` toward increasing X;
   `X < 280 / L` toward decreasing X, where `L` is the playing-area length in
   millimeters) **and** there is a clear vector to the goal mouth, shoot.
   **Shoot hard:** a shot is struck firmly, not rolled in; among the shots
   that score (as the AI judges them), the hardest is played. Any other
   flick that would score is also played the way that sends the ball over
   the line fastest, so goals do not trickle in. A bold team also takes
   some shots that may be saved (see [Risk](#risk)). Shots are
   not bound by the balanced advance rule, which covers moves.
2. **Keep possession and avoid fouls:** Contact the ball before any defender.
   If a direct path risks illegal contact, choose another figure; consider a
   bank pass only when no direct pass works (see
   [Clear lanes and bank passes](#clear-lanes-and-bank-passes)). Never aim a
   shot off a wall. The attacking player may choose any available player piece for a
   flick; it need not use all three touches with the current piece. Follow
   the balanced advance rule (see [Attacking flicks](#attacking-flicks)):
   possession safety first (a piece behind the ball, the ball near a
   teammate, not exposed to a block-flick), then more progress up to
   100 mm (more or less for a bold or cautious team), then lower flick strength. Do not maximize distance for its own
   sake.
   
   **Touch strategy:**
   - **Touches 1-2:** Advance the ball forward under the balanced advance rule, keeping it within safe reach of a teammate.
   - **Touch 3 (Critical decision point):** Choose one of:
     - **Shot** (if scoring conditions are met)
     - **Direct Pass** (traditional pass to a teammate)
     - **Setup Pass** (a short, angled nudge that angles the ball trajectory to create space and moves the flicker out of the way, allowing a teammate to continue possession with a clear, safe next contact)
     
     A setup pass does not reset the current piece's touch counter unless the ball touches another figure; the receiver's touch counter resets to 0 upon receiving the ball.
   - **Touch reset:** After the third consecutive flick, the ball must touch another friendly figure, an opposing figure, or the opposing goalkeeper to reset that figure's counter. Never attempt a fourth consecutive flick without this reset.
3. **Advance:** When the higher priorities permit, move the ball forward
   (`X` increasing toward the opponent's goal) or position a receiver in a
   useful forward zone.
4. **Step back:** If no safe forward or sideways move exists, make a
   deliberate step back that leaves a clear, legal next contact.
5. **Last resort:** If no flick keeps possession, play the most useful
   flick that still touches the ball legally: a shot first, then the ball
   left nearest the opponent's goal (see
   [Attacking flicks](#attacking-flicks)).
6. **Stuck:** If no flick can legally touch the ball, make a block-flick
   style move to obstruct the opponent; possession then changes (see
   [Attacking flicks](#attacking-flicks)). With the ball at rest in its
   own goal area, its goalkeeper plays the ball out instead, if it can
   (see [Goalkeeper](#goalkeeper)).

### Defender

The defending player's primary objective is to prevent a goal while keeping
the block-flick legal. During the response window, it may move one field piece
to obstruct a shot or passing route. If it does not make a move, the attack
continues.

1. **Avoid illegal contact:** Never touch the ball or an attacking figure
   during a block-flick. An invalid block is discarded and resets all
   attacking field-piece touch counters to zero.
2. **Block shots:** When the ball is in or near the shooting area, place a
   figure on the line between the ball and the center of the goal mouth.
   "Near" means within the 280 mm shooting depth plus a 100 mm margin, so
   within 380 mm of the defended goal line (provisional, to tune). The
   blocking figure must stand at least 60 mm (the goal-area depth) from
   its own goal line: a figure closer than that, beside its goalkeeper,
   covers little of the goal the goalkeeper does not, so it does not
   count as blocking the shot line, and another figure steps up. With
   the ball itself inside the goal area the shot is left to the
   goalkeeper.
3. **Intercept passes:** Otherwise, position a figure between the ball and
   the nearest uncontrolled attacking figure. Every attacking field piece
   except the one that last touched the ball counts as uncontrolled; they
   are taken in order of distance from the ball. Only figures within
   700 mm of the ball count, so no defending figure is held back to guard
   a longer lane. This is a choice of which passes are worth guarding, not
   a limit on the flick: at full strength the ball can travel more than
   1,080 mm.

In each case, move the piece closest to the ball that can legally reach the
blocking position within its strength cap. If a piece already blocks that
route, block the next most useful route with a different piece instead.
Near goal, a shot-line move may use 10 points more cap (see "Strength
cap").

4. **Close in:** If no piece can reach across any route within its cap,
   move the piece that can end nearest an open route (the shot line
   first, then the pass lanes) as far toward it as its cap allows,
   legally, so that it can block on a later turn. The move must bring it
   meaningfully closer (10 mm or more, provisional).

**No pointless fetching:** near goal, a figure closing in on the shot line may
come from far away. If it would still end more than 300 mm from the ball, too
far to matter, and a nearer figure can block a pass lane, the nearer figure
moves instead (Q139). A figure from further off that ends close to the ball is
still a good move, and stays.

**Near goal, the shot line first:** with the ball within 380 mm of the
defended goal line, the order is: block the shot line; otherwise close in
on it (unless that would be pointless fetching, above); otherwise block a
pass lane; otherwise close in on a pass lane.
Pieces already blocking a route stay where they are, with one
exception: if no free piece can block the open shot line, a piece that
is guarding a pass lane may leave it to block the shot line (a full
block, not a closing move). Measured in matches, the shot line first
ends fewer attacks with the attacker boxed in (stuck) and more with a
save, a block or the ball over the goal line; freeing a lane guard for
the shot, with only pass lanes in reach counted, took scoring from
about 7.3 to 5.4 goals per 30 minutes over 120 matches. Keeping
shot-line blocks out of the goal area (rule 2) left scoring about the
same over 120 matches but raised saves by two thirds (72 to 122), with
somewhat more stuck attacks (117 to 156).

### Thinking skills

On top of the priorities above, each AI player has three skills. Each is a
dial from 0 (never) to 1 (always): how often the player stops to think that
way.

| Skill | What it does |
|---|---|
| **Creating chances** | Near the opponent's goal with no scoring shot, the attacker looks for the flick that leads to the best shot after the defender's reply |
| **Playing the odds** | Before a flick, the attacker tries it in simulation with real flick error. If it works less than 90% of the time, it looks for a clearly better one, with progress still counting |
| **Reading the danger** | Near its own goal, the defender checks whether the attack could still score after its usual block. If so, it compares other legal blocks, including between an attacker and the ball, and plays the one that leaves the least danger. The strength limits on blocks are the same |

An average player has all three dials at 0.5. Each team's Attack, Judgement and
Defence ratings set its own dials (see [Team ratings](#team-ratings)).

### Team ratings

Each AI player has five ratings from 0 to 100, which cover all of its pieces. **50 is
the average player**, and everything else in this document describes play between
average players with a balanced style unless it says otherwise.

| Rating | What it sets | At 0 | At 50 | At 100 |
|---|---|---|---|---|
| **Accuracy** | The size of the error on every real flick (see [Flick accuracy](#flick-accuracy)) | 1.15 times average | Average | 0.85 times average |
| **Attack** | How often the player looks for a chance to create | Never | Half the time | Always |
| **Judgement** | How often it plays the odds | Never | Half the time | Always |
| | How often it rushes a flick | One in twenty | Never | Never |
| **Defence** | How often it reads the danger | 30% of the time | Half the time | 85% of the time |
| | How often it misses its block altogether | One in twenty | Never | Never |
| **Goalkeeping** | How soon its goalkeeper reacts to a shot | 0.35 seconds | 0.25 seconds | 0.20 seconds |
| | How far short of its place its goalkeeper may stop between flicks | Up to half its slide | Never short | Never short |

- In between, each figure changes in even steps. The five are balanced, so that each is worth
  about the same (see [Implementation status](#implementation-status)).
- **A rushed flick** is any other flick that would keep the ball if struck perfectly, picked
  without comparing it with the rest. A flick that scores is never given up for one (Q143).
- **Overall rating:** the average of the five.
- **What a player knows:** it allows for its own accuracy when it weighs up a flick,
  and otherwise expects an average opponent, goalkeeper included.
- **How much they should matter:** the better team should win most of its matches, but not all, and
  an upset should come from luck, not skill. Against an average team, one rated 60, 75 or 100 in
  everything should take about 57%, 70% or 95% of the points, counting a draw as half (Q137, Q147).
  An upset means a real gulf, such as a 20 beating an 80.

### Styles

A style changes how a team plays, not how good it is, so it does not count towards the
overall rating and should not make a team win more. Three are planned (Q136): Risk, which is
built, then Passing and Formation.

#### Risk

Risk runs from 0 (cautious) through 50 (balanced) to 100 (bold). In between, each figure changes
in even steps. A balanced team plays by the rules above. Only bold teams break faster (Q148).

| What it sets | Cautious (0) | Balanced (50) | Bold (100) |
|---|---|---|---|
| How far from its nearest piece the ball may stop and still count as safe | 60 mm | 100 mm | 250 mm |
| The most ground a flick gets credit for | 60 mm | 100 mm | 200 mm |
| How far the ball may run before a flick counts as overhit | 120 mm | 200 mm | 300 mm |
| Shots that may be saved | Never | Never | Always, if they should score at least one time in four |
| Forgets that the defender's reply could cut it off (see "Anticipating the block" under [Attacking flicks](#attacking-flicks)) | Never | Never | Three times in ten |
| Thinks twice: plays the odds on flicks that its Judgement would have let pass | Half of them | Never | Never |

- The first three are what you see. A bold team plays fewer, longer flicks and breaks faster, and a cautious
  one builds up slowly, close to its own pieces.
- The last two are the price of boldness and the reward of caution. Without them, a bold team won too
  often and a cautious one too seldom.
- A bold team still sets up a better chance first, if waiting a turn gives one.

### Clear lanes and bank passes

- **Clear lane:** A shot or pass has a clear lane if simulating the flick with
  the real physics, on a copy of the current board, gives the intended result
  without a foul or loss of possession. The simulation accounts for every
  piece's footprint and for wall rebounds with their restitution. No separate
  minimum clearance is defined. The defender uses the same check. This rule is
  provisional and will be reviewed in testing.
- **Bank pass:** A pass that deliberately rebounds off a boundary wall (a
  touchline, or a goal line outside the goal mouth) on its way to a
  teammate. The attacker considers a bank pass only when no direct pass has
  a clear lane.
- **No bank shots:** The attacker never deliberately aims a shot on goal off
  a wall; shots are direct. A flick whose ball happens to rebound off a wall
  is still legal and may score; only deliberate wall aiming at the goal is
  excluded.

## Engine state cycle

1. The attacking player chooses a field piece and makes a flick.
2. Apply the flick impulse and resolve physics until the attack settles.
3. Check contact, foul, possession, and goal states.
4. If play continues, give the defender a 0.10-second window to make one
   block-flick or skip the response.
5. Validate any block-flick, then continue with the next attacking flick.

If the attacker is stuck (no flick can legally touch the ball), step 1 is its
block-flick style move, and step 3 transfers possession.

Resolve competing collision events in order of time of contact rather than by
arbitrary processing order. If two events happen at exactly the same moment,
a defending piece's touch takes precedence; for example, a defender touching
the ball at the instant it reaches the goal line or goal mouth counts as a
touch by the defender. The physics engine works out the exact time of every
contact.

## Implementation status

This section records what the code does today, so that rules above are not
mistaken for implemented behavior. See [MODULES.md](MODULES.md) for the module
guide. Core modules are named for their responsibility, not for a mode: the
AI tester and the match both use the same physics, planner and turn
controller.

Measurements below dated before 2026-12-22, or without a date, were made with the
earlier physics engine unless they say otherwise. They explain why a rule was
chosen; the current figures are under "Scenario harness" and "Match harness".

### Implemented

- **Physics:** Headless circle physics for pieces and the ball, with the
  goalkeeper as an immovable 21 × 8 mm rectangle (a corner hit rebounds
  diagonally), round goalposts, wall and net rebounds, goal-line possession
  transfers, shooting-area goal eligibility (judged from the ball center when
  the flick begins), and own goals. Between contacts a body slides in a
  straight line and slows at a steady rate, so its position at any moment is
  a formula. The engine works out when the next contact, rebound or stop
  will happen, jumps straight there, applies it, and looks for the next one.
  Two things follow. The ball always leaves along the true line of contact.
  And the frame rate cannot change the result, so with no flick error every
  live flick ends exactly where the AI simulated it (unless it meets a goalkeeper
  that is quicker or slower than average, which the attack does not expect). A whole flick takes
  about 0.3 ms to simulate, about 24 times faster than the earlier engine,
  and agreed with a very fine run of it (0.07 mm at the median, over 557
  recorded flicks).
  Contacts are recorded in the order they happen, with a defending piece's
  touch first in a true tie (see "Engine state cycle"). The board can be
  saved and put back, which is how an illegal block-flick is undone. The
  goalkeeper's reaction to a shot is part of the physics, so live play and
  the AI's simulations share it; the attack's simulations use an average reaction. A team's dummy goalkeeper can be put on the
  board as a circular figure that may stand only behind its own goal line,
  in its net or beside it within the goal-area width, then taken off again.
  The rod goalkeeper can also slide into the ball at a set speed (a knock);
  the AI no longer uses this since Q104.
- **Attack direction:** The home team attacks toward increasing X and the away
  team toward decreasing X. The planner accepts an attack direction and mirrors
  its calculations, so both teams get identical plans for mirrored positions.
- **Attacking AI:** Per-team planning of shots, short advances, direct passes,
  and third-touch setup passes, with the three-consecutive-touch limit,
  approach paths that avoid teammates and obstacles, and the shot > setup >
  possession priority order. Advances are offered at 30, 60 and 100 mm of
  ball movement (a cautious team stops at 60, and a bold one goes on to 150 and 200) and ranked by the balanced advance rule (possession safety,
  then controlled flicks, then progress toward the goal mouth up to 100 mm,
  then strength). The last two were added on 2026-12-18 after match
  testing showed play drifting to the wings and full-strength flicks from
  close range (Q106; `PROGRESS_TOWARD_GOAL_EVERYWHERE` and
  `PREFER_CONTROLLED_FLICKS`): over 120 seeded matches, a tenth more shots
  and a sixth fewer attacks entering the shooting area out wide, with
  scoring about the same (91 to 94 goals). On 2026-12-20 the "slow siege"
  was stopped (Q109): with every shot blocked, the attack used to inch
  the ball toward the goal mouth and walk it in, so a fifth of goals
  began under 100 mm from the goal line. Progress now counts only until
  the ball is 150 mm from the goal-mouth centre (`STOP_THE_SLOW_SIEGE`),
  and inside the shooting area a flick that leaves more open goal from
  the ball ranks before progress (`PREFER_SHOOTING_ANGLE`: 25 rays across
  the goal mouth, each blocked by any piece or keeper in the way, the
  open part counted as an angle in 3-degree steps, none within 60 mm of
  the goal line). Over 120 seeded matches: goals beginning under 100 mm
  out 19 to 15 (inside the goal area 12 to 10), all goals 94 to 87,
  fewer stuck attacks (141 to 131) and missed flicks (154 to 142). The
  "exposed" test uses the
  block-flick strength cap. The planner sees every opposing field piece as a
  circle of its real size, so it does not propose shots, passes or advances
  through them, and the opposing goalkeeper as its rectangle. Shots are aimed at several points across the
  goal mouth (the center and points 20 mm and 38 mm to either side, keeping
  the ball inside the posts), and simulation picks one that scores.
  Each aim is planned to stop the ball just behind the goal line, so each
  is also offered at 1.5, 2 and 3 times that strength (at most full
  strength), and the shots are simulated strongest first: the hardest
  shot that scores in simulation is played (`PREFER_STRONG_SHOTS`).
  Over 120 seeded matches the median shot strength rose from 0.66 to
  0.91 with scoring about the same (78 to 82 attacking goals).
- **One-two lookahead (built, switched off):** among equally safe
  flicks, up to three are played out with the defender's reply, and one
  after which a different piece has a good next flick is preferred
  before progress (`ONE_TWO_LOOKAHEAD`). Measured over 60 matches it
  changed the chosen flick in only 9% of the decisions it checked, left
  scoring and three-touch runs unchanged and made decisions about 60%
  slower, so it is off; kept as a named setting for a later
  intelligence trait.
- **Aimed long passes on a last touch:** when the chosen flick would be
  an exploratory one that sends the ball more than 200 mm without
  scoring, a piece on its last touch plays an aimed long pass instead,
  if one keeps the ball and is no worse than a step back: up to 20
  passes are simulated, aimed to stop 60, 100 or 150 mm short of a
  teammate with touches left (and 50 mm to either side at 100 mm), at
  the strength the planner gives for that distance
  (`LONG_PASSES_ON_LAST_TOUCH`, Q95 D, kept 2026-12-21). Over 120 seeded
  matches unaimed hoofs on a last touch fell by a third (95 to 64) and
  full-strength last touches from 169 to 150, with scoring about the
  same (87 to 84 goals). The planner's pass strengths run 35 to 60 mm
  long in simulation, so the ball usually stops nearer the teammate
  than aimed. A first version, which also replaced controlled
  exploratory flicks with a forward long pass, cost about a tenth of the
  goals and was not kept.
- **Chance-based shooting (built, switched off):** with the ball in the
  shooting area and no shot that scores with perfect aim, up to three
  shots (planned with and without the keeper as an obstacle) are each
  simulated eight times with flick errors drawn as for a real flick,
  from a generator seeded from the board; a shot with a chance of 50%
  or more ranks like a goal, one of 25% to 50% beats a flick on the
  piece's last touch and fallback flicks but not a safe move on touches
  1 and 2 (`CHANCE_BASED_SHOOTING`, Q107, Q108). Measured over 120
  matches on 2026-12-20: a quarter more shots and about a fifth more
  goals (94 to 112), but the extra goals came from close in (under
  100 mm out, 19 to 33), so it is off for ordinary play. Bold teams use its
  estimate of a shot's chance (see "The Risk style" below).
- **Creating chances (Q127 to Q129):** with the ball within 480 mm of the
  goal line and no scoring flick chosen, the attacker plays out each
  promising flick, the defender's reply and the goalkeeper's move, then
  tries the shot it would have next with real flick error. The best flick is
  played if it gives at least a 25% chance and beats the usual choice
  (`sim_ai_chances.py`). Over 120 seeded matches: 86 goals with players who
  never look, 126 at half and 152 with players who always look.
- **Playing the odds (Q130):** built as described under "Thinking skills"
  (`sim_ai_odds.py`): 12 tries of the chosen flick, then up to eight
  others. Over 120 seeded matches at half, missed flicks fell from 135 to
  105 and attacks blocked by a defender from 299 to 233, with goals 126 to
  134.
- **Firm goals:** an exploratory or last-resort flick that would score is
  swapped for the one that sends the ball over the line fastest
  (`FIRM_GOALS`). A typical goal crosses at about 850 mm/s.
- **Simulation-verified flicks:** Before a flick is used, it is simulated on a
  copy of the world through the normal physics. Flicks that miss the ball,
  strike another piece before the ball, touch an opposing piece, lose
  possession or put the ball into the team's own goal are rejected, and so
  is a flick whose ball touches the team's own goalkeeper
  (`NEVER_PLAY_OFF_OWN_KEEPER`; measured over 60 seeded matches: goals 37
  to 42, stuck attacks 83 to 74, goal-line transfers 68 to 46). A
  flick is also rejected, unless it scores, if
  afterward no piece that may flick next has a clear, in-range straight path
  to the ball. If no planner candidate survives, exploratory flicks around the
  ball are simulated, which allows sideways and backward moves when they leave
  the ball near a teammate or in the shooting area.
- **Bank passes:** When no direct shot, setup, advance or pass survives
  simulation, the planner proposes passes that rebound off one wall: either
  touchline, or the attacked goal line outside the goal-area span (where a
  touch would hand possession over). The team's own goal line is never
  used. The aim allows for the wall's 0.65 restitution, and simulation
  confirms the pass reaches the teammate. There are no bank shots. The
  trigger is one named setting, so a later intelligence trait can widen
  it.
- **Deliberate step back and loop guard:** A flick that moves the ball more
  than 50 mm back is treated as a step back and is used only when no forward or
  sideways move survives; among step backs, one that leaves a piece behind the
  ball (ready to push it forward) is preferred. The controller remembers where
  the ball stopped earlier in the attack, and a flick that returns it within
  8 mm of one of those positions ranks after a step back. Progress is
  measured as getting closer to the centre of the goal mouth (everywhere
  since Q106; before, only inside the shooting area), so a ball pinned
  beside the goal is worked along the goal line toward it, and a ball out
  wide is brought inward.
- **Lone forward lookahead:** A flick that leaves the piece in possession on
  its final touch, with no other piece within flick range of the ball, can
  only be followed by a shot. Outside the shooting area it is a dead end and
  ranks last of all (it is not forbidden). Inside the shooting area it keeps
  its rank only if simulating one flick further finds a scoring shot. When
  nothing better than a dead end exists, stronger exploratory flicks are tried
  so the piece can carry the ball into the shooting area in time.
- **Defender lookahead:** When a candidate flick uses up its piece's
  touches without scoring or reaching a teammate, or leaves only one
  attacking piece with a clear, in-range path to the ball, it is
  simulated, the defender's real block-flick (or closing move) and the
  goalkeeper's slide are played on the result, and if no attacking piece
  with touches left (the flicking piece included, if it has any) then
  has a clear, in-range path to the ball, the flick ranks as a dead end.
  Up to four such checks per decision, in rank order; each of the two
  triggers has its own named setting (both on for equal players). In
  matches the single-route check cut stuck attacks by about a quarter
  without changing the scoring.
- **Support preference (built, switched off):** a ranking rule that
  prefers flicks leaving at least two attacking pieces with a clear,
  in-range path to the ball over flicks leaving one, before progress
  (the expert "groups of three"). Measured in 20 matches it did not
  reduce stuck attacks (they rose), so it is off for equal players; it
  is kept as a named setting for a later passing-style trait, which
  could also give some teams a long-ball style.
- **Fouls in play:** Illegal contact and teammate contact before the ball are
  judged from the ordered contact record, and smashing from the defending
  pieces' positions before and after the flick (5 mm, two or more pieces in
  their half; planned shots and goals exempt). Each changes possession. The
  attacking AI uses the same rulings to reject its own candidate flicks. The
  three-touch limit is enforced by the planner.
- **Defending:** After every attacking flick that keeps possession, the
  defending player makes one block-flick: the shot line first when the ball
  is within 380 mm of its goal line, otherwise the pass lanes to the
  uncontrolled attackers within 700 mm of the ball (longer lanes are not
  guarded), nearest first, then the shot line. A route already
  blocked keeps its piece in place and the next route is blocked with a
  different piece; near goal, if no free piece can block the open shot
  line, a piece guarding a pass lane may leave it to block the shot line.
  A shot-line block counts only 60 mm or more from the defended goal
  line, so a piece beside its own keeper does not hold the shot line
  (`SHOT_BLOCK_OUTSIDE_GOAL_AREA`). The piece closest to the ball that can reach a blocking
  spot within its distance-based cap (30% of a full flick within 100 mm of
  the ball, rising to 70% at 400 mm) moves. Each block-flick is simulated
  first, so it never touches the ball or an attacking piece; the real one is
  still checked after it settles, and an illegal one is undone with every
  attacking touch count reset. If no legal block exists, the defender
  closes in: the piece that can end nearest an open route (shot line
  first, then pass lanes) moves toward its nearest blocking spots as far
  as its cap allows, simulated first, and only if it ends at least 10 mm
  nearer the route. Only if no closing move exists either does the
  defender not move. Near goal (the ball within 380 mm), the shot line
  comes before the pass lanes for closing moves too (block it, else
  close in on it, else block a pass lane, else close in on one), and
  shot-line moves get 10 points more cap; the attacker's lookahead
  predicts the same reply. A closing move on the shot line that would end more
  than 300 mm from the ball gives way to a nearer piece's block on a pass lane
  (`NEARER_BLOCK_BEYOND_MM`, Q139). That changes about one reply a match; over 32
  full matches goals, saves and stuck attacks stayed within chance (8.4 to 8.3,
  6.5 to 6.9 and 10.1 to 10.7 a match). Always preferring the nearer block gave
  more stuck attacks, missed flicks and close-in goals, so it was not kept.
  Each is a named setting. After the field response (or no move), the
  goalkeeper slides to its position as described under "Goalkeeper"
  (angle bisector near goal, middle otherwise), checked first so it
  touches nothing; the next attacking flick waits until it has stopped.
  The attacker's lookahead on a final touch plays the goalkeeper's move
  too. The response window is not enforced on planning time.
- **Reading the danger (Q131):** built as described under "Thinking skills"
  (`sim_ai_danger.py`). The attacker's lookahead still expects the usual
  block. Over 32 full matches at half it took goals from 10.3 to 8.7 a
  match, with as many saves.
- **Team ratings (Q136):** built as described under "Team ratings"
  (`sim_traits.py`), one set for each team. `--home` and `--away` choose
  the ratings in the match view and the match harness: one number for everything
  (`--home 80`), or named ratings with the rest at 50
  (`--away attack=80,defence=30`). The Risk style is given the same way
  (`--home 80,risk=100`).
- **The ratings, measured one at a time (2026-12-27 to 2026-12-30):** each against an average
  team over 64 full matches, changing nothing else. The margins are in
  goals a match, give or take about 0.3:

  | Rating | Points at 100 | Margin at 100 | Points at 0 | Margin at 0 |
  |---|---|---|---|---|
  | Accuracy | 66% | +1.2 | 33% | -1.1 |
  | Attack | 66% | +0.9 | 40% | -0.8 |
  | Judgement | 60% | +0.6 | 30% | -1.1 |
  | Defence | 61% | +0.7 | 31% | -1.1 |
  | Goalkeeping | 59% | +0.6 | 31% | -0.95 |

  - **Defence (Q138, Q147):** missing half its blocks, a 0 took only 5% of the points. Missing one in ten, and
    never or always reading the danger, it still counted for twice as much as the others (-2.2 and +1.4).
  - **Judgement (Q143):** without rushing, a 0 was hardly worse than average (-0.2).
  - **Accuracy:** at half and 1.5 times the average error, 100 gave +3.8 and 0 gave -2.2, so the range
    was narrowed. Its two figures above were probably lucky: a slightly narrower range (0.89 and 1.11
    times) gave +0.3 and +0.2. Taken together, it is worth about 0.7 either way.
  - **Goalkeeping:** the attack used to know how quick the goalkeeper was and held back its shots, so
    a 100 faced 6.2 planned shots a match and made no more saves than an average one. Now it makes 4.4 saves
    against 3.4. A slow reaction alone cost nothing, because the attack only takes shots that would
    beat an average goalkeeper; stopping short of its place is what makes a 0 weak.
- **Whole teams (Q147, 2026-12-30):** teams with the same rating in everything, over 32 full matches
  each (64 for the 60, played just before Defence was toned down):

  | Pairing | Won / drew / lost | Points | Average margin |
  |---|---|---|---|
  | 60 against 50 | 30 / 11 / 23 | 55% | +0.2 |
  | 75 against 50 | 20 / 2 / 10 | 66% | +1.4 |
  | 100 against 50 | 29 / 3 / 0 | 95% | +4.4 |
  | 0 against 50 | 0 / 1 / 31 | 2% | -4.7 |
  | 80 against 20 | 30 / 1 / 1 | 95% | +4.6 |
- **The Risk style (Q148, 2026-12-30):** built as described under "Risk". Average teams that differ only
  in style, over 64 full matches each, with margins give or take about 0.3:

  | Pairing | Won / drew / lost | Points | Average margin |
  |---|---|---|---|
  | Bold against balanced | 24 / 16 / 24 | 50% | 0.0 |
  | Cautious against balanced | 29 / 12 / 23 | 55% | +0.1 |

  - **What held breaks back** was the safe reach, not the limit on distance. In 157 break positions, a longer flick
    would have kept the ball in 95, but was the first choice in only 3.
  - **How it shows:** a bold team makes about 200 flicks a match, where its opponent makes about 280. Nearly a
    third of them send the ball over 150 mm, against one in seven for a balanced team. Its matches have about 9 goals.
  - **Why it has a price:** with only its longer reach and its shots, a bold team was worth +0.7 goals a match, and a
    cautious one, with only its shorter reach, -0.5 (32 matches each). Shots that may be saved are too rare to even that out.
    A bold team that forgot the defender's reply every time, or six times in ten, lost by about 0.4 or 0.5.
- **Getting back (built, switched off):** a defender whose pieces have all
  been passed brings one back in front of its goal (`GETTING_BACK`). It
  works, but the attack then scores round it, so goals did not fall (Q132).
  Kept for a later defensive trait, or 11-a-side.
- **Last-resort flick and stuck attacker move:** When no flick can keep
  the ball and the opponent has field pieces that respond, the attacker
  plays a last-resort flick: the planner's shots (planned without the
  goalkeeper as an obstacle) and exploratory flicks (chosen without the
  opposing pieces and goalkeeper as obstacles, so a ball pinned against
  them can still be played, and including near-grazing contacts up to
  18 mm off the ball's center, which reach a ball wedged behind the
  goalkeeper) are simulated, up to 48, and the best one that touches
  the ball with no foul, no own goal and no rebound off its own keeper
  is played (a goal, then a shot, then a flick that keeps the ball, then
  the ball left nearest the opponent's goal). Only if none exists does
  the attacker move one piece across the opponent's nearest route to the
  ball under the same cap and legality rules, and possession then
  changes. Opponents more than a full flick (600 mm) from the ball are ignored
  (`STUCK_BLOCKS_IN_REACH_ONLY`, Q144). Before that, a ball running loose could lie for
  half a minute while both teams blocked routes nobody could use; now it is played in about 6
  seconds. Over 32 full matches, goals, saves and stuck attacks stayed within chance. If there is no such move, it brings a piece round to the nearest
  spot from which it could play the ball, going round a crowd if it must
  (`sim_ai_recovery.py`, Q131 to Q133). If there is nowhere to go either, a
  piece within 100 mm of the ball moves away from it: the gentlest move that
  gives a piece of either team a clear way to the ball, or else the one that
  ends furthest from it. That was added on 2026-12-27, after a ball boxed in by a
  goalkeeper and three of its own pieces could never have been played again. It
  freed all 120 test boards like it, and changed none of 120 seeded matches. If no
  legal move exists at all, possession changes at once.
- **Goalkeeper playing the ball out:** Built as described under
  "Goalkeeper": when the team would otherwise make its stuck move and
  the ball is at rest in its own goal area (240 × 60 mm, the goal mouth
  or the net), the dummy's flicks (aimed from straight out to 60 degrees either
  side, every 15 degrees, at 30%, 50%, 70% and full strength, the dummy
  2 mm behind the ball on the aim line with its whole base behind the
  goal line, within the net's depth and the goal-area width) are
  simulated, up to 40 in all, and chosen as described there; one that
  leaves a field piece a clear next contact, then the ball out of the
  goal area, then nearer a teammate, ranks first. The dummy slides in from beside the goal for
  half a second on the match clock before its flick, and is taken off
  once play has stopped. If time is up while it slides in, the flick is
  dropped, the dummy slides back from where it is, and the half ends
  once it is at rest. Measured in 20 seeded matches: 2 play-outs,
  one dummy flick that kept the ball and one knock that handed it over
  (the ball was wide of the goal mouth, and no move kept it). Finding a
  play-out can take a second or more, but it is rare. A flick that keeps the ball but moves it less than 1 mm is left
  out. In one full match on 2026-12-30, the ball was pinned between a post and
  the goalkeeper, and the dummy played the same flick until full time. Now the ball changes
  hands. A ball behind the
  keeper (Q99, Q101, Q102): after the field search, if the chosen flick
  is not a planned one, the dummy's flicks are simulated and the best
  one that keeps the ball with a clear next contact is played instead
  (two named settings, one for the trigger and one for the spots
  beside the net). Measured over 120 seeded matches (seeds 0 to 119):
  dummy flicks 17 to 79, goal-line transfers 119 to 75, stuck attacks
  207 to 137, own goals 3 to 1, attacking goals 82 either way, saves
  126 to 107. The rod keeper's sideways knock, built first (at 300,
  600 and 900 mm/s, toward the ball's side), was switched off on
  2026-12-18 (Q104, `KEEPER_KNOCK_PLAY_OUT`): it was used once in 60
  seeded matches, and switching it off changed only that match.
- **Flick accuracy:** Built as described under "Flick accuracy": a
  bell-shaped error, at most 1.5 degrees of aim and 4.5% of strength, drawn
  from a seeded generator for each real flick as it is applied (so
  planning in the background does not change the draws), with
  block-flicks kept within their cap, and the aim error of a flick at
  the ball scaled down within 100 mm of it (one named setting). Measured
  over 60 seeded matches, misses from within 100 mm of the ball almost
  vanish and the match totals change only within chance. The match turns it on by default
  with a generator seeded from the match seed; the scenario harness and
  the AI tester keep exact flicks unless asked.
- **Turn controller:** Touch counts, touch resets on a pass to a teammate, goal
  detection, fouls, and possession loss when a flick misses the ball, the
  ball contacts an opposing piece, play settles with possession
  transferred, or a kick-off ends with the ball not wholly in the
  opponent's half; a ball touching the opposing goalkeeper first is
  ruled a save, and each goalkeeper's saves are counted; then the
  defender's response. For a kick-off it is
  told the taker, and only that piece may play the first flick. It can end the sequence on a
  loss (training) or hand the attack to the other team (match). It records
  how long each decision took (attacker and defender separately) and
  whether it used a planner candidate, a sampled fallback, a
  last-resort flick or a goalkeeper play-out.
- **Scenario harness:** Seeded random attacking scenarios run headlessly to
  report goal rate, flicks per goal, outcome counts, decision statistics and
  reproducible failing seeds. For testing only, it can add static opposing
  pieces between the ball and the goal (blockers), defending pieces on the
  2-2 formation spots that block-flick and close in, and the opposing
  goalkeeper. Reference results, 100 seeds each:

  | Attackers against | Goals | Flicks per goal |
  |---|---|---|
  | Nobody, 3 / 4 attackers | 100% / 100% | 5.0 / 4.8 |
  | 2 blockers, 3 / 4 attackers | 100% / 100% | 5.7 / 5.4 |
  | 2 defenders, 3 / 4 attackers | 85% / 93% | 7.6 / 6.9 |
  | 4 defenders, 4 attackers | 87% | 6.6 |
  | The goalkeeper, 3 / 4 attackers | 100% / 100% | 5.4 / 5.0 |
  | 4 defenders and the goalkeeper, 4 attackers | 61% | 9.8 |

  With the goalkeeper alone it stays central, as with no defenders there is
  no response window. Failed attacks mostly end with the attacker stuck, or
  in a save. The harness runs with exact flicks unless asked for flick
  accuracy (`--variation`). These per-attack rates are diagnostics, not
  match targets. As a guide, a realistic full match has about 2 to 8 goals
  in total; this is not a requirement, and the game is not restricted to
  keep scores in that range.
- **Match flow (headless):** A match between two AI players, average unless
  they are given ratings, runs without a window: the first 5-a-side match's goalkeeper and four field
  pieces per team (the goalkeepers back in the middle of their goals,
  22 mm out, at every kick-off), the field pieces in the 4-0 line defence by default, or in the 2-2 (even `Y` spacing),
  any line inside the shooting area moved out of it at kick-off as
  described under "Kick-off and restarts"; the kick-off routine (the
  taker nearest the ball placed 2 mm behind it, its line closing the gap,
  any other kicking figure kept out of the center circle; the AI plays
  the kick-off only with the taker and only with flicks that leave the
  whole ball in the opponent's half; a real kick-off that falls short
  loses possession); the kick-off placement checks (including only the
  taker inside the circle); the seeded coin toss (switched off only for the unseeded match,
  where home kicks off attacking left to right); kick-offs at the start of
  each half and by the conceding team after a goal; two halves; time up
  with play running out uncounted; half time and full time. Possession
  passes between the teams as play goes on. The engine always works with
  the home team attacking toward increasing `X`; changing ends at half
  time changes only which way the match is drawn, because the rules are
  the same at both ends. With a view, the match clock follows real time.
  Headless, it counts the time played plus a fixed allowance per decision
  (0.2 s per attacking decision, 0.05 s per defender response), so a
  seeded match repeats exactly on any machine. Every real flick has its
  seeded error (see "Flick accuracy"), so different seeds give different
  matches. After each flick has settled (and after each block-flick and
  change of possession) play pauses for **2 seconds** on the match clock
  before the next flick, about the time a player takes to line up a
  flick; the pause sets only the pace, not how a match plays. A goal is
  followed by a **5-second** pause, counted once the ball and every piece
  have stopped, then the pieces go back to their kick-off spots and the
  kick-off is taken. (Sliding the pieces back over a longer pause, as a
  player would, is built but switched off until tuning is finished.)
- **Match harness:** Seeded headless matches between two AI players, average
  unless they are given ratings, with the full-match settings (coin toss, line defence,
  goalkeepers, flick accuracy, the fixed per-decision clock
  allowance), run from the command line, by default ten matches with
  2-minute halves. It reports each match and the totals: the score,
  goals as played and scaled to 30 minutes, attacks and how each
  ended (goal, own goal, save, blocked by a defender, missed flick,
  each foul, stuck, failed kick-off, goal-line transfer, time up),
  defender responses, saves by each goalkeeper, goalkeeper play-outs
  (knocks and dummy flicks), decision times and run time. Chosen seeds can be replayed with their events listed (and
  watched in the match view's replay viewer, below), and
  matches can run on several processor cores with the same results.
  Every kick-off is the same board, but each real flick has its seeded
  error, so matches differ from seed to seed. Reference results:
  - **Ten matches from seed 0 with 2-minute halves:** 10 goals (0 to 5 a
    match); 83 attacks, ending blocked by a defender 30% of the time, time
    up 24%, stuck 14%, a goal 12%, a missed flick 8%, a save 5%, a foul 4%
    and a goal-line transfer 2%; one dummy goalkeeper flick and one illegal
    block-flick.
  - **120 matches with 2-minute halves (seeds 0 to 119):** 98 goals (no
    own goals), 6.1 per 30 minutes, and 75 saves.
  - **32 full 30-minute matches (seeds 0 to 31):** 8.0 goals each, from 4
    to 15, with 7.5 saves, 10.5 stuck attacks and 7.4 missed flicks a match.
    Short matches understate scoring, because goals are rarer just after a
    kick-off.
  - A full match takes about 25 seconds on LAPTOP with four running at once.
- **Rendering:** Pitch, score bug, timer, start menu, and piece rendering.
- **Match view:** A window shows a match between two AI players,
  average unless they are given ratings. Before it starts, the setup screen
  offers the formation for both teams (4-0 line defence, the default, or
  2-2), the half length (1, 2, 5 or 15 minutes, default 2; the full match
  keeps its 15-minute halves) and each team's ratings (see "Choosing a
  pairing"). A coin toss, decided by the seed, says who kicks off and at which end each team
  starts (Q146). The view shows
  the pieces in team colours (with a ring on the piece to play), the
  goalkeepers as rectangles in the same colours, each team's dummy
  goalkeeper resting in the frame beside its own goal (sliding into the
  net and back when it plays the ball out), the goalposts, the
  ball, the score bug with its touch indicator (the team in possession
  and the touches its piece in play has left), each team's statistics in
  a panel beside the board if the window is wide enough (at 1920 x 1017 it is,
  at the default 1280 x 900 it is not), the timer counting up
  through the match, the period, both overall ratings beside it (such as
  "RATED 80 v 40", or "RATED 50 BOLD v 50" where there is room for the style) if a team is not average and balanced, or "RATINGS HIDDEN" if they are secret, and a message line for kick-offs, goals, time up, half time,
  full time, possession changes (including saves), fouls, a weak defence
  missing its block, and the goalkeeper playing the ball out. After a goal a GOAL! banner (a
  translucent dark-green band across the middle of the pitch with yellow
  edges, a yellow "GOAL!" and the scorer and score below) fades in,
  stays through the goal pause and fades out before the kick-off; a ball
  that goes in after time is up gets none. In the second half the
  picture is turned round, as if seen from the other side of the table.
  The match can be paused, restarted, or left for the setup screen. At
  half time it stops with a HALF TIME panel showing the score and both
  teams' statistics; CONTINUE
  starts the second half. At full time a FULL TIME panel shows the same
  with REMATCH (the same settings again) and MENU (back to the setup
  screen). Its clock follows real time, so the AI's
  thinking time counts. The AI plans in the background, so the picture
  keeps going while it decides; nothing moves on the board meanwhile,
  and the choices are the same as when planning without a view. Every
  new match (START, RESTART or REMATCH) has a new seed, shown in the
  lower frame. With the real-time clock, the same seed gives the same toss and the same
  sequence of flick errors, but not exactly the same match. To watch a match that plays the same
  every time, use REPLAY.
- **Match statistics (Q140):** counted by the match itself (`sim_stats.py`),
  so they are the same in the match view and the replay viewer. Possession is a
  team's share of the match clock while the ball is in play (the pause after a
  goal is left out), as it was at the last whole minute or the end of the half. A shot is a flick the AI planned as one, or any other flick
  that ends in a goal or a save. A pass is a flick by a different piece from the
  one that made the team's flick before it in the same attack, because the ball
  rarely stops exactly at a teammate. A block is an opposing attack ended by the
  ball hitting a field piece. Flicks include the kick-off and the dummy
  goalkeeper's, but not block-flicks: a defender answers nearly every flick, so
  counting them would make both teams' figures almost the same (Q141).
- **Choosing a pairing:** the setup screen has a row of bars for each team:
  one for each of the five ratings, and OVERALL, which shows their average and
  sets all five at once. A little apart is **RISK**, the team's style, which OVERALL leaves
  alone. It fills from the middle, because neither end is better. Every bar runs from 0 to 100 and starts at 50,
  average. A click or drag moves it in steps of 5, and the mouse wheel in
  steps of 1. **RANDOM**, at the end of each row, gives that team five random ratings and a random style.
  **HIDE RATINGS** keeps both teams' ratings secret, to see whether the difference shows
  in the play: the bars show a question mark and cannot be moved, though RANDOM still works.
  They are named at full time, or on pressing SHOW RATINGS. START, REPLAY, UNSEEDED, RESTART and REMATCH all use the ratings
  chosen, and they stay as they are on returning to the setup screen. The
  command line sets what the screen opens with, such as `python demo_match.py
  --home 80 --away 40`; add `--replay 2` to go straight to seed 2 played by
  those teams. The window title names the ratings and the style if a team is not average and balanced.
- **Trial options:** `python demo_match.py --ball 270` plays with a ball that
  slows less (or more), and the window title says so. `--skill weak`,
  `average` or `expert` is a short way to open with both teams at 20, 50 or 100
  for Attack, Judgement and Defence; it cannot be combined with `--home` or
  `--away`.
- **Replay viewer:** the match view can also show exactly the match the
  match harness plays for a seed (same settings, fixed decision clock),
  so a seed named in a harness report can be watched. On the setup
  screen, type the seed into the REPLAY SEED box and press REPLAY; the
  formation, half length and ratings chosen above are used (the harness
  default is the line defence, 2-minute halves and average teams). `python demo_match.py
  --replay SEED` opens it directly. The match is recorded in the
  background while it plays. Controls: pause, back 10 seconds, next event (jump to just before the
  play leading to the next goal, save, foul, stuck attack, change of
  possession, goalkeeper play-out, kick-off or time up), speed 0.5x to
  4x, and from the start. The right arrow key also plays on to the next attacking flick and
  stops there. It draws only; it changes no rule or result.
  `AI_SEEDS.md` lists the harness seeds and what happens in each.
  **UNSEEDED** (beside REPLAY on the setup screen, or `python
  demo_match.py --unseeded`; `--exact` also works) shows the unseeded
  (exact) match instead: no flick error and no coin toss (home kicks off
  attacking left to right), so the AI and physics with no randomness at
  all. Every seed then plays the same match, so there is one unseeded
  match for each formation, half length and pairing. The replay viewer shows the
  score bug's touch indicator, the GOAL! banner and the statistics as they stood
  at each moment too. It has no half-time break, so its table appears at full
  time only.
- **Demo:** The AI tester has three modes: SANDBOX, MOVEMENT (the movement
  drill, with or without the ball) and ATTACK VS DEFENCE (three attackers
  and the ball against two draggable defenders who block-flick). Each mode
  has a MENU button (ESC also returns to the menu). ATTACK VS DEFENCE
  counts how attacks end (goals, blocked by a defender, missed, fouls,
  stuck, other) and how the defender responds (block-flicks, closing
  moves, no move, illegal), shows the response window, and rings the
  piece that block-flicked. With the ball on, the lower frame shows the
  active figure's touch count only.

### Not yet implemented

- **Spin and curl.**
- **Kick-offs in formations with a middle or lone forward:** a defending
  figure inside the center circle is not moved back yet (see
  [Kick-off and restarts](#kick-off-and-restarts)), so a match in the
  4-3-3, W-M, 2-2-1, 3-1-1, 1-2-1 or 3-0-1 cannot start.
- **The rest of the player traits:** The five ratings and the Risk style are built and balanced. Two styles are decided (Q136) and not built: Passing and
  Formation. The plan
  is in [TRAITS_PLAN.md](TRAITS_PLAN.md). Where this document says a setting is
  kept for a later trait, these are the traits meant.
- **Clear-lane logic:** The geometric planner assumes straight ball paths;
  simulation checks the real result, including wall rebounds and every
  piece's footprint. The attacker anticipates the defender's block-flick
  before a final touch or a flick that leaves a single route to the
  ball (see "Defender lookahead"; a bold team sometimes forgets), and when it looks for a chance near goal;
  otherwise it does not predict where defenders will move.
- **A support flick:** letting an attacker move a piece without playing the
  ball was considered and left out for now (Q115).
- **Tuning for realistic play:** Full matches average 8.0 goals, at the top of
  the 2 to 8 a realistic match usually has (a guide, not a requirement; see
  "Match harness"). Stuck attacks after lone runs are accepted for equal
  players, to be revisited with formations and traits; in a short trial they
  nearly vanished at 11-a-side. Illegal block-flicks, all from flick error,
  are accepted too. Tuning is done at 5-a-side, where matches are quick to
  measure; 11-a-side (10 field pieces) is a later step and the target the
  tuning should work for.
- **No-move outcome:** With no opposing field pieces on the pitch (the
  movement drill and the harness without defenders), a sequence still ends
  with a `no_plan` outcome if no safe flick exists, because a stuck
  attacker's move has nothing to obstruct. This does not happen in the
  reference scenarios. The scenario harness also stops an attack at 30
  flicks; this is a test stop only, not a game rule.
