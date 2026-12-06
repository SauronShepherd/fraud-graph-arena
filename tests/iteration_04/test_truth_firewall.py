from fraud_graph_arena.case_data.projection_contract import safe_row
def test_safe_projection_allowlist_drops_truth_fields():
    row=safe_row({'record_id':'R','label':'x','culpability':'guilty','mastermind':'E','target_entity_id':'T','expected_value':'truth'},layer='published')
    assert row=={'record_id':'R','label':'x'}
