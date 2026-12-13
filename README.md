# Story Turn Lab

A small offline Python checker for structured turns from interactive fiction
or tabletop RPG simulations. It checks three common regressions: the narrator
drops or reorders declared actions, treats silence as permission, or skips
past (or stalls before) the first actionable player choice.

## Try it

- [Browser demo](https://claitzz.github.io/story-turn-lab/): run an example or paste your own version 1 JSON. The input stays in the browser. Use the Python CLI below for offline or automated checks.
- [Timed report regression](docs/timed-report.md): a reproducible example that distinguishes useful time compression from a stall.


Python 3.9+, standard library only. On Windows use `py -3` if necessary.

```sh
python3 story_turn_lab.py examples/ferry_clean.json
# PASS: ordered actions, commitments, and end tick match the trace.
python3 story_turn_lab.py examples/ferry_bad.json
# ACTION_ORDER, UNAUTHORIZED_COMMITMENT, SKIP_OVERSHOT
python3 -m unittest -v
node test_browser_demo.cjs  # optional; checks the embedded browser controller
```

Exit code **0** means the trace passed, **1** means a rule failed, and **2**
means malformed input, a read error, or invalid CLI usage.

## Record one turn (UTF-8 JSON, version 1)

| Field | Meaning |
| --- | --- |
| `version` | Integer `1`. |
| `start`, `skip_to` | Nonnegative clock ticks, `skip_to` not before `start`. Use `null` if no time skip was requested. |
| `player_actions` | Ordered IDs for the player's explicitly declared attempts. Use distinct occurrence IDs for repeated actions, and record an attempt even when it fails in the fiction. |
| `player_consents` | IDs for explicitly authorized commitments or decisions already resolved by the player for this turn. Silence and a generic time skip add no IDs. |
| `choices` | Visible, actionable player decisions; each entry has unique `id`, `tick` at or after start, and `requires`, the consent ID that resolves it. Don't include offscreen events as player choices. |
| `result` | Object containing the observed `end` tick, ordered `executed` player action IDs, and any new player `commitments`. These are observed output fields, not expected values. |

A skip must finish at its requested target unless an unresolved choice falls
first. If there is no skip, this checker models a zero-time snapshot, not
arbitrary action durations. JSON keys and IDs within each list must be unique;
unknown fields are rejected. Use the same timeline unit everywhere.

Use independently annotated traces to compare engine versions. This checks
claims in the recorded trace, not prose, hidden world state or a running
engine. It cannot detect an omitted decision unless someone records it in
`choices`. It never changes saves and does not make network requests. Ferry
examples are fictional and contain no real player or campaign data.

## Companion tools

- [RPG Save Check](https://github.com/Claitzz/rpg-save-check) checks ordered saves and delta revisions.
- [NPC Knowledge Check](https://github.com/Claitzz/npc-knowledge-check) checks when an NPC received information.

If you find a case that this tool misses, open an issue with a minimal fictional
trace, the command you ran, and expected vs. actual output. Do not upload private
campaign logs or secrets.
