from __future__ import annotations
SAFE_LAYERS={'published','genie'}
TRUTH_LAYERS={'truth'}
# This is the package-level vocabulary.  Some canonical safe tables use
# identifiers such as ``target_entity_id`` as ordinary game metadata, so this
# set must not be widened merely because a response boundary needs a stricter
# policy.
PROTECTED_TOKENS={
    'canonical_entity','culpability','solve_gate','mastermind','guilty',
    'scoring_rule','ending_rule','expected_classification','protected_notes',
}
# Response boundaries are stricter than package validation.  These fields are
# never allowed to cross into a player-visible graph or provider result, even
# when a canonical package legitimately stores one as safe metadata.
PLAYER_RESPONSE_PROTECTED_TOKENS={
    *PROTECTED_TOKENS,
    'entity_id','target_entity_id','ending_code','expected_truth','answer_key',
    'expected_value','fraud_network_membership','harm_status','operational_role',
}

def truth_leak_paths(
    value,
    path: str = "row",
    *,
    protected_tokens: set[str] | frozenset[str] | None = None,
) -> list[str]:
    """Recursively identify protected keys/sentinel values without exposing data."""
    tokens = PROTECTED_TOKENS if protected_tokens is None else protected_tokens
    leaks=[]
    if isinstance(value, dict):
        for key, child in value.items():
            key_text=str(key).lower()
            if any(token in key_text for token in tokens) or key_text.endswith("_truth"):
                leaks.append(f"{path}.{key}")
            leaks.extend(truth_leak_paths(child, f"{path}.{key}", protected_tokens=tokens))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            leaks.extend(truth_leak_paths(child, f"{path}[{index}]", protected_tokens=tokens))
    elif isinstance(value, str):
        lowered=value.lower()
        if "do_not_show_hercule_this" in lowered: leaks.append(path)
    return leaks
def safe_row(row: dict, *, layer: str) -> dict:
    if layer not in SAFE_LAYERS: raise ValueError('projection layer must be published or genie')
    return {
        key: value
        for key, value in row.items()
        if not truth_leak_paths(
            {key: value},
            "row",
            protected_tokens=PLAYER_RESPONSE_PROTECTED_TOKENS,
        )
    }
