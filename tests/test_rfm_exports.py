from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RFM_DIR = ROOT / "reports" / "rfm"


def test_customer_export_has_one_row_per_customer():
    df = pd.read_csv(RFM_DIR / "customer_rfm.csv")
    assert len(df) == 93_358
    assert df["customer_unique_id"].notna().all()
    assert df["customer_unique_id"].is_unique


def test_frequency_reconciles_to_delivered_orders():
    df = pd.read_csv(RFM_DIR / "customer_rfm.csv")
    assert int(df["Frequency"].sum()) == 96_478
    assert (df["Frequency"] >= 1).all()


def test_scores_and_segments_are_complete():
    df = pd.read_csv(RFM_DIR / "customer_rfm.csv")
    for col in ["R_Score", "F_Score", "M_Score"]:
        assert df[col].between(1, 5).all()
    assert df["Segment"].notna().all()
    assert df["Segment"].nunique() >= 4


def test_equal_metric_values_have_equal_scores():
    df = pd.read_csv(RFM_DIR / "customer_rfm.csv")
    for metric, score in [("Recency_Days", "R_Score"), ("Frequency", "F_Score")]:
        assert df.groupby(metric)[score].nunique().max() == 1
    # Monetary is represented as a two-decimal string in the export.
    assert df.groupby("Monetary")["M_Score"].nunique().max() == 1


def test_segment_summary_reconciles_to_customer_export():
    customers = pd.read_csv(RFM_DIR / "customer_rfm.csv")
    summary = pd.read_csv(RFM_DIR / "segment_summary.csv")
    assert summary["Segment"].is_unique
    assert int(summary["Customer_Count"].sum()) == len(customers)
    assert abs(summary["Item_Revenue"].astype(float).sum() - customers["Monetary"].astype(float).sum()) < 0.02


def test_twenty_customer_sample_is_exact_subset():
    customers = pd.read_csv(RFM_DIR / "customer_rfm.csv")
    sample = pd.read_csv(RFM_DIR / "verification_sample_20.csv")
    assert len(sample) == 20
    assert sample["customer_unique_id"].is_unique
    expected = customers.set_index("customer_unique_id").loc[sample["customer_unique_id"]].reset_index()
    pd.testing.assert_frame_equal(sample, expected, check_dtype=False)
