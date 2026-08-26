Code Review

Bug: parse_zone early exit ignores nb_drones for start/end hubs

utils.py:38-50

if start_end_hub is True:
    max_drones = nb_drones   # correctly set here...

if len(parts) == 3:
    return Zone(
        ...
        max_drones=1,        # ...but ignored here, hardcoded 1
    )

If a start or end hub has no [...] metadata, max_drones is set to nb_drones and then immediately discarded by the early return. The hub gets max_drones=1 instead of nb_drones, so only one drone could ever occupy the
start hub. Any map whose start/end hub line has no color attribute would silently break.

Fix: use the variable, not the literal:
if len(parts) == 3:
    return Zone(name=name, x=x, y=y, color="none",
                zone_type="normal", max_drones=max_drones)

---
Logic: no-path error doesn't abort

simulation.py:440-442

if not drone.path:
    print(f"ERROR: Drone {drone.id} has NO PATH! ...")

No sys.exit() or exception follows. The simulation continues with a pathless drone that will never move, and the eventual deadlock message won't clearly indicate why. Either exit here or raise, so the error is surfaced
 immediately instead of being buried under a later deadlock report.

---
Dead code: old_position_name in Phase 1

simulation.py:339

old_position_name = drone.position.name   # set...
moved = self.move_normal_drone(drone)
if not moved:
    continue
drones_that_moved.add(drone.id)
movements.append(f"D{drone.id}-{drone.position.name}")  # never read

old_position_name is never referenced in Phase 1. Phase 2 has the same variable and does use it (line 368 checks drone.position.name != old_position_name). The Phase 1 copy is dead. Remove it.

---
Clarity: unused drone parameter

simulation.py:97-115

def can_move_to_zone(self, drone: Drone, zone_name: str) -> bool:
    return self.capacity_manager.can_enter_zone(zone_name)

def can_use_connection(self, drone: Drone, connection_name: str) -> bool:
    return self.capacity_manager.can_use_connection(connection_name)

drone is accepted by both methods but neither uses it. Every call site passes it. This signals to a reader that the drone matters for capacity decisions when it doesn't — e.g., priority drones getting preference.
Either use the parameter or remove it.

---
Clarity: connection capacity is checked twice before starting restricted transit

simulation.py:184 and 144-146

start_restricted_move calls can_use_connection, which calls CapacityManager.can_use_connection, which calls connection.is_full(). Then it calls start_transit, which performs the exact same current_drones >=
max_link_capacity check again before reserving. One of the two checks should be removed. Since start_transit is the function that actually reserves the connection, it makes sense to keep the check there and drop the
one in start_restricted_move.

---
Clarity: start_restricted_move doesn't explain deferred zone check

simulation.py:183-187

The comment says "Check the connection capacity" but says nothing about zone capacity. This makes a reader ask: why isn't the destination zone checked here? The answer — zone capacity is deferred to complete_transit on
 the next turn — is non-obvious and worth a one-line comment:

# Only check connection capacity here. Zone capacity is checked
# in complete_transit() on the following turn, because the drone
# doesn't enter the zone until then.

---
Clarity: two ConnectionState wrappers sharing one Connection

simulation.py:455-467

self.connection_states[connection_name] = ConnectionState(conn)
self.connection_states[reverse_connection_name] = ConnectionState(conn)

Both entries wrap the same conn object. Since current_drones lives on conn itself (via PrivateAttr), incrementing/decrementing through either direction correctly affects the same object — but this is entirely implicit.
 A reader has to trace the object graph to understand why bidirectional lookups don't double-count capacity. A comment explaining that both wrappers intentionally share the same Connection would prevent confusion.

---
Wrong inline comment (confirmed)

simulation.py:328

# ---------------------- PHASE 1: Complete all restricted-zone transits

Phase 1 calls move_normal_drone and explicitly skips drones in transit. The docstring above simulate_turn (lines 303-311) has it right. The inline comment is wrong and should read something like # PHASE 1: Normal
movement to non-restricted zones.





---

  2 things from Mistral review:

  │                          My finding                           │                                         Already known?                                          │
  ├───────────────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ Phase 1 wrong comment                                         │ Yes — confirmed from Mistral                                                                    │
  ├───────────────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ Two ConnectionState wrappers sharing one Connection (clarity) │ Partially — Mistral flagged unused methods, but the shared-state confusion is a different angle │
  └───────────────────────────────────────────────────────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────┘

  More things from claude review:

  ---
  New findings not in the Mistral review or the previous check

  Bug (actual breakage):
  - parse_zone early exit hardcodes max_drones=1 even when start_end_hub=True, discarding the nb_drones value that was correctly computed one line above. Any start/end hub without color metadata gets silently capped at 1
   drone.

  Logic (silent failure):
  - calculate_shortest_path prints an error when A* returns no path but doesn't abort. The simulation continues with a pathless drone, which eventually causes a deadlock with no clear cause.

  Dead code Mistral missed:
  - old_position_name on line 339 inside Phase 1 is assigned but never read. (Mistral noted old_position_name only in the context of Phase 2, where it is used correctly.)

  Unused parameter Mistral missed:
  - drone: Drone is accepted by can_move_to_zone and can_use_connection but ignored inside both. Every call site passes it, implying drone identity affects capacity checks when it doesn't.

  Redundancy Mistral missed:
  - Connection capacity is checked twice on the path to starting a restricted transit: once in start_restricted_move via can_use_connection, and again inside start_transit. The duplicate check is harmless but misleading.

  Missing explanation Mistral missed:
  - start_restricted_move comments only mention checking connection capacity, with no note that zone capacity is deliberately deferred to complete_transit. This looks like an omission to any reader.
