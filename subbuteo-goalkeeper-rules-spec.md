# Subbuteo Goalkeeper & Boundary Rules Spec (Pygame Implementation Guide)

## Overview
In official Subbuteo (FISTF / ESA rules), the **rod-mounted goalkeeper can never be flicked at the ball**, and physical perimeter walls do not exist (balls crossing the goal line or touchline immediately go out of play). To clear or play a live ball with the goalkeeper, the defending team must substitute the rod keeper for a flickable **Spare (Dummy) Goalkeeper** while in possession.

---

## 1. Rod Goalkeeper vs. Spare (Dummy) Goalkeeper

| Attribute | Rod Goalkeeper | Spare (Dummy) Goalkeeper |
| :--- | :--- | :--- |
| **Primary Role** | Shot-stopping and blocking within the 6-yard goal area. | Clearing dead/trapped balls, goal kicks, and sweeper-keeper play. |
| **Allowed Movement** | Manual sliding/positioning along the rod; may be lifted above pitch height to block shots. | Standard finger-flicked figure (same physics and 3-flick limit as outfield players). |
| **Flicking at Ball** | **Illegal.** Shoving or flicking the rod keeper into a stationary ball is a foul. | **Legal.** Can clear, pass, dribble, or shoot anywhere on the pitch. |
| **Mutual Exclusivity** | Only **one** goalkeeper type may be active on the pitch at a time. Having both active simultaneously is a foul resulting in a penalty kick. |

---

## 2. State Transition Rules (Entry, Play & Exit)

1. **Entry Condition (Subbing On):**
   * The defending player may swap the rod keeper for the spare keeper **only** when the ball is stationary (`ball.speed < STOP_THRESHOLD`) and the defending team holds possession.
   * Players **cannot** sub the spare keeper on mid-turn during an opponent's attack.
2. **Spawn Placement:**
   * Withdraw/disable the rod keeper completely into the back of the net.
   * Spawn the spare keeper anywhere inside or directly behind the 6-yard goal area.
3. **Active Play & Consecutive Flicks:**
   * Once placed, the spare keeper operates identically to any outfield piece (up to **3 consecutive flicks** per player turn).
   * The spare keeper is not restricted to the penalty area and can roam the pitch.
4. **Defensive Interceptions (The Open-Goal Risk):**
   * If the spare keeper misses the ball or turns over possession, the player **cannot** immediately put the rod keeper back in.
   * While out of possession, the spare keeper may make standard defensive block flicks between opponent shots to intercept passes or defend the open net.
5. **Exit Condition (Restoring Rod Keeper):**
   * The rod keeper can only return when the ball is stationary and **one** of three events occurs:
     * **Possession Regained:** The defending team regains possession (provided `dummy_touched_ball == True` from its initial entry).
     * **Dead-Ball Restart:** Play stops for a goal kick, flick-in (throw-in), free kick, or penalty.
     * **5-Flick Limit:** The attacking team completes **5 consecutive flicks** without scoring or losing possession (FISTF tournament rule).

---

## 3. Pygame Implementation & State Machine Logic

### Resolving Ball-Wedging Against Physical Boundaries
* **Option A — Authentic Swap Mechanic (Recommended for Wall Physics):**
  * When the ball comes to rest near the goal line/touchline corner and is held or contested by the defending team, enable a `SWAP_TO_DUMMY_KEEPER` action.
  * Disable the rod keeper's collision body, spawn the flickable dummy keeper entity inside the 6-yard box with a clearance buffer from the ball, and switch `keeper_mode = "DUMMY"`.
* **Option B — True Tabletop Out-of-Bounds:**
  * Replace solid perimeter walls at the pitch lines with trigger zones. Once the ball's full radius crosses the goal line or touchline, pause physics, award a Goal Kick or Corner Kick, and spawn the dummy keeper for goal kicks.

### Recommended State Variables & Reference Logic

```python
class GoalkeeperManager:
    def __init__(self, team_id: str):
        self.team_id = team_id
        self.mode = "ROD"  # "ROD" or "DUMMY"
        self.dummy_touched_ball = False
        self.opponent_flicks_since_swap = 0
        self.consecutive_dummy_flicks = 0

    def can_swap_to_dummy(self, ball_is_stationary: bool, possessing_team: str) -> bool:
        return (
            self.mode == "ROD"
            and ball_is_stationary
            and possessing_team == self.team_id
        )

    def swap_to_dummy(self, spawn_pos: tuple[float, float]):
        self.mode = "DUMMY"
        self.dummy_touched_ball = False
        self.opponent_flicks_since_swap = 0
        self.consecutive_dummy_flicks = 0
        # Disable rod_keeper collider; activate dummy_keeper entity at spawn_pos

    def can_restore_rod(
        self,
        ball_is_stationary: bool,
        possessing_team: str,
        is_dead_ball_restart: bool,
    ) -> bool:
        if self.mode != "DUMMY" or not ball_is_stationary:
            return False
        if is_dead_ball_restart:
            return True
        if possessing_team == self.team_id and self.dummy_touched_ball:
            return True
        if self.opponent_flicks_since_swap >= 5:
            return True
        return False

    def restore_rod(self):
        self.mode = "ROD"
        self.dummy_touched_ball = False
        self.opponent_flicks_since_swap = 0
        self.consecutive_dummy_flicks = 0
        # Despawn dummy_keeper entity; re-enable rod_keeper collider
```
