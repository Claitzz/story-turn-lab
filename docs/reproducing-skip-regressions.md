# Reproduce a skipped decision in three traces

A ferry keeper offers passage in exchange for standing watch. The player asks
about the price and requests a time skip, but has not agreed to work. A story
engine should pause at the offer rather than assume acceptance. If the player
explicitly agrees, routine time can advance.

Run from the repository root:

| Command | Expected |
|---|---|
| `python story_turn_lab.py examples/ferry_clean.json` | Exit 0. No assent; stop at tick 35. |
| `python story_turn_lab.py examples/ferry_bad.json` | Exit 1. Report `ACTION_ORDER`, `UNAUTHORIZED_COMMITMENT`, and `SKIP_OVERSHOT`. |
| `python story_turn_lab.py examples/ferry_explicit_yes.json` | Exit 0. Explicit assent; resume at tick 60. |

The first and third traces differ by the recorded assent and its consequences.
They test the expected behavior of the checker and do not certify a live
story engine. All traces use fictional data.

## Report an issue

Include the checker revision, Python version, exact command, a minimal
fictional JSON trace, and expected versus actual exit code and diagnostics.
If you adapt a real regression, remove personal details and replace the plot
and names with fictional equivalents before sharing. Keep traces and game
saves out of issue reports unless you have permission to publish them.
