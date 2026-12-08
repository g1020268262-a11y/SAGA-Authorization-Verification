"""Pure finite policy evaluation, extracted from the original Decision Bridge."""

import hashlib
import json
import re

IDENTITY = re.compile(r"[a-z0-9._+-]+@[a-z0-9.-]+:[a-z0-9._+-]+\Z")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode())


def budget_decision(budget):
    if type(budget) is not int or budget < -1:
        raise ValueError("Invalid budget (integer >= -1 required)")
    return {"budget": budget, "budget_class": "Positive" if budget > 0 else "Negative" if budget < 0 else "Zero",
            "decision": "Allow" if budget > 0 else "Deny"}


def evaluate(context):
    """Closed grammar: lowercase ASCII exact AID, literal UID:*, or *."""
    try:
        if not isinstance(context, dict) or not IDENTITY.fullmatch(context["target"]):
            raise ValueError("Invalid concrete target")
        rules = context["rules"]
        if not isinstance(rules, list):
            raise ValueError("Rules must be an ordered list")
        ids = set()
        matches = []
        unsupported = False
        for pos, rule in enumerate(rules):
            if not isinstance(rule, dict) or type(rule["position"]) is not int or rule["position"] != pos:
                raise ValueError("Invalid rule position")
            if not isinstance(rule["id"], str) or not rule["id"] or rule["id"] in ids:
                raise ValueError("Invalid or duplicate rule id")
            ids.add(rule["id"])
            budget_decision(rule["budget"])
            pattern = rule["pattern"]
            if not isinstance(pattern, str):
                raise ValueError("Pattern must be a string")
            if pattern == "*":
                rank, matched = 0, True
            elif IDENTITY.fullmatch(pattern):
                uid, name = pattern.split(":")
                rank, matched = 4 * len(uid) + 8 * len(name), pattern == context["target"]
            elif pattern.endswith(":*") and IDENTITY.fullmatch(pattern[:-1] + "x"):
                uid = pattern[:-2]
                rank, matched = 4 * len(uid) + 2, context["target"].split(":")[0] == uid
            else:
                unsupported = True
                continue
            if matched:
                matches.append((rank, rule))
        if unsupported:
            return {"status": "Unsupported", "reason": "Pattern outside closed grammar"}
        top = max((rank for rank, _ in matches), default=None)
        winners = [rule for rank, rule in matches if rank == top]
        if len(winners) > 1:
            return {"status": "Unsupported", "reason": "Equal highest specificity"}
        winner = winners[0] if winners else None
        return {"status": "OK", "winning_rule": winner["id"] if winner else None,
                "specificity": top, **budget_decision(winner["budget"] if winner else 0)}
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        return {"status": "Invalid", "reason": str(exc)}


def policy_hash(context):
    return fingerprint(context["rules"])
