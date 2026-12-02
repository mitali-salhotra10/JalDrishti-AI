"""
test_explainability_proof.py - Mathematical Proof & Zero-Hallucination Regression Tests

Verifies that:
1. Every catchment's 4-pillar and 13-indicator contribution decomposition sums
   exactly to its S2 AHP score (within 0.05 rounding tolerance).
2. MAR and SWH threshold gate summaries align 100% with authoritative Phase 7/8 categories.
3. Zero-fabrication checklist wording never claims '0 existing structures' when inventory is unavailable.
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.explainability_engine import PILLAR_SPEC, build_proof_ledger

PROCESSED = ROOT / "data" / "processed"


def test_proof_ledger_exists_and_reconstructs_s2_scores():
    ledger_path = PROCESSED / "jaldrishti_catchment_proof_ledger.csv"
    assert ledger_path.exists(), "jaldrishti_catchment_proof_ledger.csv missing"

    df_ledger = pd.read_csv(ledger_path)
    df_eval = pd.read_csv(PROCESSED / "jaldrishti_phase7_evidence_assessment.csv")

    assert len(df_ledger) == 518
    assert df_ledger["HYBAS_ID"].nunique() == 518

    merged = df_ledger.merge(df_eval[["HYBAS_ID", "score_S2_AHP_Expert"]], on="HYBAS_ID", how="inner")
    assert len(merged) == 518

    # Check 13-indicator additive identity
    contrib_cols = [
        f"contrib_s2_{col}"
        for p_cfg in PILLAR_SPEC.values()
        for col, _, _, _ in p_cfg["indicators"]
    ]
    ind_sum = merged[contrib_cols].sum(axis=1)
    assert np.allclose(ind_sum, merged["score_S2_AHP_Expert"], atol=0.05)

    # Check 4-pillar additive identity
    pillar_cols = [f"pillar_contrib_s2_{k.lower()}" for k in PILLAR_SPEC]
    pil_sum = merged[pillar_cols].sum(axis=1)
    assert np.allclose(pil_sum, merged["score_S2_AHP_Expert"], atol=0.05)


def test_gate_traces_match_authoritative_categories():
    df_ledger = pd.read_csv(PROCESSED / "jaldrishti_catchment_proof_ledger.csv")
    df_eval = pd.read_csv(PROCESSED / "jaldrishti_phase7_evidence_assessment.csv")
    merged = df_ledger.merge(df_eval, on="HYBAS_ID", how="inner")

    mar_cat_a = merged[merged["provisional_action_category_MAR"].str.startswith("Category A")]
    assert len(mar_cat_a) == 12
    assert mar_cat_a["mar_gate_summary"].str.startswith("ELIGIBLE (Cat A)").all()

    swh_cat_a = merged[merged["provisional_action_category_SWH"].str.startswith("Category A")]
    assert len(swh_cat_a) == 75
    assert swh_cat_a["swh_gate_summary"].str.startswith("ELIGIBLE (Cat A)").all()

    # Consensus verdict consistency for Tier 1
    tier1 = merged[merged["consensus_priority_tier_revised"].str.startswith("Consensus Tier 1")]
    assert len(tier1) == 76
    assert tier1["consensus_rule_verdict"].str.startswith("TIER 1 PASS").all()


def test_in_memory_build_matches_disk():
    disk_df = pd.read_csv(PROCESSED / "jaldrishti_catchment_proof_ledger.csv")
    mem_df = build_proof_ledger(project_root=ROOT, write_csv=False)
    assert list(disk_df.columns) == list(mem_df.columns)
    assert np.allclose(disk_df["reconstructed_s2_score"], mem_df["reconstructed_s2_score"])


def test_checklist_zero_fabrication_and_proof_columns():
    from app import load_all_data, generate_field_visit_checklist

    df_master, _ = load_all_data()
    assert "pillar_score_climate_stress" in df_master.columns
    assert "mar_gate_trace" in df_master.columns
    assert "swh_gate_trace" in df_master.columns

    sample_row = df_master.iloc[0]
    checklist = generate_field_visit_checklist(sample_row)
    assert "approx. 0 existing structures" not in checklist
    assert "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS" in checklist
    assert "Consensus Rule Verdict" in checklist
    assert "MAR Gate Trace" in checklist


def test_infiltration_proxy_no_cm_hr_mislabeling():
    """Ensure dimensionless Soil Permeability Index is never labeled in cm/hr in active UI, code, or DPR sheets."""
    targets = [
        ROOT / "app.py",
        ROOT / "src" / "jaldrishti" / "explainability_engine.py",
        ROOT / "scripts" / "generate_dpr_screening_sheets.py",
        ROOT / "data" / "processed" / "jaldrishti_catchment_proof_ledger.csv",
        ROOT / "reports" / "dpr_screening_sheets" / "DPR_SCREENING_TEMPLATE.md",
    ]
    for path in targets:
        text = path.read_text(encoding="utf-8")
        assert "cm/hr" not in text, f"Found disallowed 'cm/hr' unit label in {path}"

    dpr_sheets = list((ROOT / "reports" / "dpr_screening_sheets").rglob("*HYBAS_*.md"))
    assert len(dpr_sheets) == 87
    for sheet in dpr_sheets:
        assert "cm/hr" not in sheet.read_text(encoding="utf-8"), f"Disallowed 'cm/hr' in {sheet}"
