import importlib.util
from pathlib import Path
import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "src" / "build_rfm_analysis.py"
spec = importlib.util.spec_from_file_location("rfm_pipeline", SCRIPT)
rfm_pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rfm_pipeline)

def test_equal_values_receive_equal_scores():
    values = pd.Series([1, 1, 1, 2, 2, 3, 4, 4])
    scores = rfm_pipeline.score_metric(values, higher_is_better=True)
    assert pd.DataFrame({"v": values, "s": scores}).groupby("v").s.nunique().max() == 1

def test_recency_direction_is_reversed():
    values = pd.Series([1,2,3,4,5,6,7,8,9,10])
    scores = rfm_pipeline.score_metric(values, higher_is_better=False)
    assert scores.iloc[0] > scores.iloc[-1]

def test_scores_are_bounded():
    values = pd.Series([1,1,1,2,3,4,5,5,6])
    for direction in (True, False):
        assert rfm_pipeline.score_metric(values, direction).between(1,5).all()

def test_one_order_customers_with_ties():
    scores = rfm_pipeline.score_metric(pd.Series([1]*20), True)
    assert scores.nunique() == 1

def test_segment_fallback():
    assert rfm_pipeline.assign_segment({"R_Score":3,"F_Score":2,"M_Score":2}) == "Promising Customers"
