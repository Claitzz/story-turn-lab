"""Audit structured interactive-story turn traces without editing them."""

import argparse
import json
import sys
from pathlib import Path

MAX_TICK = 9_007_199_254_740_991


class InputError(ValueError):
    """Input failed strict loading or schema checks."""


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise InputError(f"Invalid JSON constant: {value}")


def load(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8"),
        object_pairs_hook=_unique_object,
        parse_constant=_invalid_constant,
    )


def _record(value, fields, where):
    if not isinstance(value, dict) or set(value) != set(fields.split()):
        raise InputError(f"{where} must contain exactly: {fields}")
    return value


def _tick(value, where):
    if type(value) is not int or not 0 <= value <= MAX_TICK:
        raise InputError(f"{where} must be an integer from 0 to {MAX_TICK}")
    return value


def _name(value, where):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise InputError(f"{where} must be a nonempty trimmed string")
    return value


def _names(value, where):
    if not isinstance(value, list):
        raise InputError(f"{where} must be an array")
    names = [_name(x, where) for x in value]
    if len(set(names)) != len(names):
        raise InputError(f"{where} must contain unique IDs")
    return names


def check(trace):
    trace = _record(trace, "version start skip_to player_actions player_consents choices result", "trace")
    if type(trace["version"]) is not int or trace["version"] != 1:
        raise InputError("version must be 1")
    start = _tick(trace["start"], "start")
    target = start if trace["skip_to"] is None else _tick(trace["skip_to"], "skip_to")
    if target < start:
        raise InputError("skip_to cannot precede start")

    expected = _names(trace["player_actions"], "player_actions")
    consents = set(_names(trace["player_consents"], "player_consents"))
    result = _record(trace["result"], "end executed commitments", "result")
    end = _tick(result["end"], "result.end")
    executed = _names(result["executed"], "result.executed")
    commits = _names(result["commitments"], "result.commitments")

    if not isinstance(trace["choices"], list):
        raise InputError("choices must be an array")
    seen = set()
    boundary = target
    for raw in trace["choices"]:
        item = _record(raw, "id tick requires", "choice")
        ident = _name(item["id"], "choice.id")
        tick = _tick(item["tick"], "choice.tick")
        permission = _name(item["requires"], "choice.requires")
        if ident in seen or tick < start:
            raise InputError("choice IDs must be unique and choice ticks cannot precede start")
        seen.add(ident)
        if permission not in consents:
            boundary = min(boundary, tick)

    findings = []
    if executed != expected:
        findings.append(("ACTION_ORDER", "Executed player action IDs must equal the declared IDs in order."))
    for ident in commits:
        if ident not in consents:
            findings.append(("UNAUTHORIZED_COMMITMENT", f"No explicit consent was given for {ident!r}."))
    if end < start:
        findings.append(("TIME_REVERSED", f"End tick {end} precedes start tick {start}."))
    elif end < boundary:
        findings.append(("SKIP_STALLED", f"Stopped at {end}; expected progress to {boundary}."))
    elif end > boundary:
        findings.append(("SKIP_OVERSHOT", f"Ended at {end}; must stop at {boundary}."))
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="UTF-8 JSON trace file")
    args = parser.parse_args(argv)
    try:
        findings = check(load(args.trace))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"INPUT_ERROR: {exc}", file=sys.stderr)
        return 2
    if not findings:
        print("PASS: ordered actions, commitments, and end tick match the trace.")
        return 0
    for code, message in findings:
        print(f"{code}: {message}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
