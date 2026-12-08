"""Audit the fresh ACP, OTK and ACT symbolic runs against the retained formal evidence."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from proofs.shared.policy_provenance import verified_reference

ACP = ROOT / "proofs/acp_tamarin"
OTK = ROOT / "proofs/otk_transfer/implementation"
ACT = ROOT / "proofs/quota_validation"
VERDICTS = re.compile(r"^[ \t]*(\w+) +\((all-traces|exists-trace)\): +(verified|falsified|analysis incomplete)\b", re.M)
FORMULAS = re.compile(r'^lemma\s+(\w+)\s*:\s*(?:(all-traces|exists-trace)\s*)?"([^"]+)"', re.M)
WARNING = re.compile(r"^\s*(?:warning|error|fatal)\b", re.M | re.I)


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def formulas(path):
    return [(name, scope or "all-traces", statement)
            for name, scope, statement in FORMULAS.findall(path.read_text(encoding="utf-8"))]


def verdicts(summary, case):
    rows = summary["cases"][case]["results"]
    return {name: (item["type"], item["actual"]) for name, item in rows.items()}


def tamarin_audit(fresh, old, expected_count):
    summary, baseline = (load(path / "summary.json") for path in (fresh, old))
    assert set(summary["cases"]) == set(baseline["cases"])
    assert not summary["problems"] and not baseline["problems"]
    assert summary.get("all_conclusive", summary.get("native_complete"))
    assert "Tamarin version 1.12.0" in (fresh / "tamarin-version.stdout.txt").read_text(encoding="utf-8")
    assert (fresh / "maude-version.stdout.txt").read_text(encoding="utf-8").strip() == "3.5.1"
    results = []
    for case, entry in summary["cases"].items():
        folder = fresh / case
        proof = folder / "proof.spthy"
        parsed = folder / "parse.stdout.txt"
        raw = VERDICTS.findall((folder / "verify.stdout.txt").read_text(encoding="utf-8"))
        actual = {name: (scope, result) for name, scope, result in raw}
        assert len(raw) == len(actual) and all(v in {"verified", "falsified"} for _, v in actual.values()), case
        assert actual == verdicts(summary, case) == verdicts(baseline, case), case
        assert actual == verdicts({"cases": {case: load(folder / "results.json")}}, case)
        assert {name: scope for name, scope, _ in formulas(parsed)} == {n: scope for n, (scope, _) in actual.items()}
        assert formulas(parsed) == formulas(proof) == formulas(old / case / "parse.stdout.txt")
        assert "All wellformedness checks were successful" in proof.read_text(encoding="utf-8")
        assert not re.search(r"\bsorry\b", proof.read_text(encoding="utf-8"))
        for phase, field in (("parse", "parse"), ("verify", "proof")):
            recorded = load(folder / (phase + ".command.json"))
            assert recorded["exit_code"] == 0 and not recorded["timeout"] and entry[field] == recorded
            assert not WARNING.search((folder / (phase + ".stderr.txt")).read_text(encoding="utf-8"))
        graphs = load(folder / "traces.json")["graphs"]
        labels = [graph["jgLabel"] for graph in graphs]
        dot = folder / "traces.dot"
        digraphs = re.findall(r'^digraph "([^"]+)" \{', dot.read_text(encoding="utf-8"), re.M)
        assert labels == digraphs
        rendered = subprocess.run(["dot", "-Tdot", str(dot)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
        assert not rendered.stderr
        results.append({"case": case, "queries": len(actual), "verified": sum(v == "verified" for _, v in actual.values()),
                        "falsified": sum(v == "falsified" for _, v in actual.values()), "graphs": len(graphs)})
    assert sum(row["queries"] for row in results) == expected_count
    return results


def main():
    acp_fresh = ACP / "evidence/staging-native-20261208"
    acp_old = ACP / "evidence/20261124T111257499246Z-reviewed"
    acp_cases = tamarin_audit(acp_fresh, acp_old, 64)
    generated = {row["case"]: sha(acp_fresh / "models" / (row["case"] + ".spthy")) for row in acp_cases}
    for name in generated:
        path = Path("models") / (name + ".spthy")
        current, old = (folder / path for folder in (acp_fresh, acp_old))
        assert current.read_bytes() == old.read_bytes(), name
        assert len(formulas(current)) == 16

    otk_fresh = OTK / "evidence/staging-native-20261208"
    otk_old = OTK / "merge-validation-20261208-round2-f4b039b-formal-reviewed"
    model_hash = sha(OTK / "saga_otk_source.spthy")
    assert model_hash == "9ca6268e7e7f3e1f4c3af3036d09150057ae0f21a0ff417738c13bf8847ff9eb"
    assert load(otk_fresh / "summary.json")["model_sha256"] == model_hash
    otk_cases = tamarin_audit(otk_fresh, otk_old, 121)

    stage_tlc = ACT / "evidence/staging-native-20261208-privacy-reviewed"
    old_tlc = ACT / "evidence/delivery-20261024T150331844425Z-reviewed"
    summary = load(stage_tlc / "summary.json")
    assert summary["all_expected_outcomes_observed"] and summary["syntax_ok"]
    before = {item["name"]: item for item in load(old_tlc / "summary.json")["cases"]}
    after = {item["name"]: item for item in summary["cases"]}
    assert set(before) == set(after) and len(after) == 10
    comparisons = []
    for name, item in after.items():
        assert item["expected_outcome_observed"] and not item["timed_out"]
        assert item["observed_violations"] == before[name]["observed_violations"]
        assert item["property_result"] == before[name]["property_result"]
        case = stage_tlc / name
        raw = (case / "stdout.log").read_text(encoding="utf-8")
        assert re.findall(r"Invariant (\w+) is violated", raw) == item["observed_violations"]
        assert (case / "state_graph.dot").is_file() and not (case / "stderr.log").read_bytes()
        with (stage_tlc / "inputs/delivery_configs" / (name + ".cfg")).open("rb") as fresh:
            assert fresh.read() == (old_tlc / "inputs/delivery_configs" / (name + ".cfg")).read_bytes()
        comparisons.append({"case": name, "result": item["property_result"],
                            "violations": item["observed_violations"], "states": item["states"]})
    assert (stage_tlc / "inputs/SagaQuotaDelivery.tla").read_bytes() == (ACT / "SagaQuotaDelivery.tla").read_bytes()
    assert (stage_tlc / "inputs/SagaQuotaDelivery.tla").read_bytes() == (old_tlc / "inputs/SagaQuotaDelivery.tla").read_bytes()

    reference = load(ROOT / "reference/SOURCE_MANIFEST.json")
    assert len(reference["files"]) == 31
    for name in reference["files"]:
        verified_reference(ROOT, name)
    for entry in load(ROOT / "upstream/proverif/SOURCE_MANIFEST.json")["entries"]:
        assert sha(ROOT / entry["path"]) == entry["sha256"]
    print(json.dumps({"ACP": {"queries": 64, "cases": acp_cases, "generated_model_sha256": generated},
                      "OTK": {"queries": 121, "cases": otk_cases, "model_sha256": model_hash},
                      "ACT_TLC": {"cases": comparisons}, "fixed_reference_files_verified": 31,
                      "upstream_proverif_files_verified": 4}, indent=2))


if __name__ == "__main__":
    main()
