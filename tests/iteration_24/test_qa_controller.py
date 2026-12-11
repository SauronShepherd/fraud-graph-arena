from __future__ import annotations

import importlib.util
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "scripts" / "run_qa_controller.py"
SPEC = importlib.util.spec_from_file_location("run_qa_controller", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def test_manifest_has_disjoint_named_domains() -> None:
    payload = MODULE.load_manifest()
    domains = MODULE.domain_checks(payload)
    assert len(domains) == 9
    assert {domain.domain_id for domain in domains} == {
        "selection",
        "comics",
        "board-hud",
        "graph",
        "genie",
        "local-analytics",
        "radio",
        "cases",
        "accessibility-responsive",
    }


def test_manifest_rejects_overlapping_write_scopes() -> None:
    payload = {
        "schema_version": "fga.qa.agent-domains.v1",
        "domains": [
            {"id": "a", "checks": [["python", "-c", "pass"]], "write_scope": ["same"]},
            {"id": "b", "checks": [["python", "-c", "pass"]], "write_scope": ["same"]},
        ],
    }
    try:
        MODULE.validate_manifest(payload)
    except ValueError as error:
        assert "write scope overlap" in str(error)
    else:
        raise AssertionError("overlapping write scopes must fail closed")


def test_manifest_requires_existing_checkout_relative_cwd() -> None:
    payload = {
        "schema_version": "fga.qa.agent-domains.v1",
        "domains": [
            {"id": "bad", "cwd": "..", "checks": [["python", "-c", "pass"]]},
        ],
    }
    try:
        MODULE.validate_manifest(payload)
    except ValueError as error:
        assert "escapes checkout" in str(error)
    else:
        raise AssertionError("domain cwd must stay inside the checkout")


def test_web_domain_uses_web_package_directory() -> None:
    domain = next(domain for domain in MODULE.domain_checks(MODULE.load_manifest()) if domain.domain_id == "graph")
    assert domain.cwd == "apps/web"
    assert (ROOT / domain.cwd / "package.json").is_file()


def test_domain_worker_records_pass_and_fail() -> None:
    pass_domain = MODULE.DomainCheck("pass", "Pass", ".", (), (), "test", (("python", "-c", "print('ok')"),))
    fail_domain = MODULE.DomainCheck("fail", "Fail", ".", (), (), "test", (("python", "-c", "raise SystemExit(3)"),))
    assert MODULE.run_domain(pass_domain, 10)["verdict"] == "PASS"
    failed = MODULE.run_domain(fail_domain, 10)
    assert failed["verdict"] == "FAIL"
    assert failed["correction_queue"][0]["status"] == "OPEN"


def test_policy_failure_cannot_be_aggregated_as_pass() -> None:
    preflight = {"branch_verdict": "PASS", "policy_check": {"verdict": "FAIL"}}
    assert MODULE.aggregate_verdict(preflight, [{"verdict": "PASS"}]) == "FAIL"
