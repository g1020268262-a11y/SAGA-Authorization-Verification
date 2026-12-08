"""Verify local ACP policy observations and fixed reference bytes without Git history."""

import hashlib
import json
from pathlib import Path

from .policy_evaluator import budget_decision, evaluate, fingerprint, policy_hash


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def eol_encodings(data):
    lf = data.replace(b"\r\n", b"\n")
    return (("git-blob-raw", data), ("uniform-LF", lf), ("uniform-CRLF", lf.replace(b"\n", b"\r\n")))


def checked_archive_bytes(raw, historical, expected_blob):
    """Identify the exact Git blob or its explicit uniform line-ending encodings."""
    if blob(historical) != expected_blob:
        raise ValueError("Observation Git blob differs from the pinned identifier")
    for encoding, candidate in eol_encodings(historical):
        if raw == candidate:
            return {"working_bytes_sha256": sha(raw), "git_blob_sha1": expected_blob,
                    "git_bytes_sha256": sha(historical), "verified_encoding": encoding}
    raise ValueError("Observation differs from the pinned bytes")


def verified_reference(root, original_path):
    root = Path(root)
    if Path(original_path).is_absolute() or ".." in Path(original_path).parts:
        raise ValueError("Expected a relative source path")
    reference = root / "reference"
    manifest = json.loads((reference / "SOURCE_MANIFEST.json").read_bytes())
    entry = manifest["files"][original_path]
    raw = (reference / original_path).read_bytes()
    if entry["original_path"] != original_path or entry["commit"] != manifest["commit"]:
        raise ValueError(f"Source provenance mismatch: {original_path}")
    if sha(raw) != entry["sha256"] or blob(raw) != entry["git_blob_sha1"]:
        raise ValueError(f"Fixed source bytes differ: {original_path}")
    return raw, entry, manifest


def bind_observations(root, data):
    root = Path(root).resolve()
    source_path = data["source_path"]
    source, source_binding, manifest = verified_reference(root, source_path)
    if source_binding["git_blob_sha1"] != data["source_blob"]:
        raise ValueError("Fixed matcher differs from the audited source")
    history = manifest["acp_matcher_historical_git_blobs"]
    if history.get(data["revision"]) != data["source_blob"]:
        raise ValueError("ACP collection source differs from the fixed matcher")
    results = {}
    for name, case in data["cases"].items():
        observation_path = (root / case["path"]).resolve()
        if not observation_path.is_relative_to(root / "proofs/acp_tamarin/observations"):
            raise ValueError("Observation must be in the ACP snapshot directory")
        raw = observation_path.read_bytes()
        if sha(raw) != case["snapshot_sha256"]:
            raise ValueError(f"{name}: snapshot SHA-256 mismatch")
        pinned = next((value for _, value in eol_encodings(raw)
                       if blob(value) == case["blob"] and sha(value) == case["historical_git_sha256"]), None)
        if pinned is None:
            raise ValueError(f"{name}: original observation Git blob mismatch")
        observation = json.loads(raw)
        source_revision = observation["base_commit"]
        archived_source_sha = observation["source_sha256"]
        known_matcher = (source_revision == source_binding["commit"] or history.get(source_revision) == data["source_blob"])
        normalized_encoding = next((kind for kind, value in eol_encodings(source)
                                    if sha(value) == archived_source_sha), None)
        if observation["source"] != source_path or not known_matcher or normalized_encoding is None:
            raise ValueError(f"{name}: observation source binding mismatch")
        if case["format"] == "stage1":
            field = case["field"]
            if field not in ("actual_specific_deny_then_wildcard_allow", "actual_wildcard_allow_then_specific_deny"):
                raise ValueError(f"{name}: not an observed matcher field")
            observed_rules = observation["rules"]
            if field == "actual_wildcard_allow_then_specific_deny":
                observed_rules = list(reversed(observed_rules))
            observed_budget = observation[field]
        elif case["format"] == "bridge-observation-v1":
            observed_rules = observation["rules"]
            observed_budget = observation["actual_budget"]
        else:
            raise ValueError(f"{name}: unknown observation format")
        if observation["aid"] != data["aid"] or fingerprint(observed_rules) != fingerprint(case["rules"]):
            raise ValueError(f"{name}: observed policy, order, or identity mismatch")
        context = {"policy_id": "acp-" + name, "policy_version": "1", "initiator": data["aid"],
                   "target": data["aid"], "receiver": "aid_A",
                   "receiver_binding": "symbolic policy owner; not recorded by matcher",
                   "source": source_path, "source_sha256": archived_source_sha, "source_commit": source_revision,
                   "rules": [{"id": f"r{i}", "position": i, **rule} for i, rule in enumerate(case["rules"])]}
        context["policy_hash"] = policy_hash(context)
        spec = evaluate(context)
        observed = budget_decision(observed_budget)
        if spec["status"] != "OK" or spec["budget"] != case["spec"] or observed["budget"] != case["observed"]:
            raise ValueError(f"{name}: evaluated inputs differ from the audited configuration")
        results[name] = {"spec": spec, "implementation_observation": observed,
                         "source_commit_metadata": source_revision,
                         "source_observation_sha256": archived_source_sha,
                         "source_observation_encoding": normalized_encoding,
                         "observation_path": case["path"],
                         "original_observation_path": case["original_path"],
                         "observation_bytes": checked_archive_bytes(raw, pinned, case["blob"]),
                         "context_sha256": fingerprint(context)}
    return {"binding": "local pinned bytes; historical commits retained as metadata",
            "source": source_binding, "cases": results}
