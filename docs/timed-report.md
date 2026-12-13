# Regression fixture: The mill's supply report

A fictional town's mill is running low on sacks. At hour 0, the player issues
routine orders, expressly authorizes keeping the lanterns burning, and asks
to skip to hour 52. The keeper's confirmation at hour 12 requires no fresh
decision. The mill clerk reads a separate report at hour 30; it only becomes
actionable for the player when a runner delivers it at hour 32. At that point
the player must decide whether to authorize a purchase. The skip must pause
with 20 hours remaining and must not record an order or acceptance. Only
player-facing choices are listed in the input; the clerk's private reading at
hour 30 is deliberately absent.

- `timed_report_pause.json`: the expected hour-32 pause, no commitment.
- `timed_report_stall.json`: identical except for an hour-12 stop; must fail.

```sh
python3 story_turn_lab.py examples/timed_report_pause.json
# PASS; exit 0
python3 story_turn_lab.py examples/timed_report_stall.json
# SKIP_STALLED: Stopped at 12; expected progress to 32. Exit 1.
python3 -m unittest -v test_timed_report
```

These traces exercise the checker, not a mounted game, its save files, or prose.
