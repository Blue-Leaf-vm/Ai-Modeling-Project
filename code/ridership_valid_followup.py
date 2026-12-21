"""Post-hoc Train/Valid analysis. This script never constructs Test labels or scores."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
from sklearn.inspection import permutation_importance

EXPECTED_SHA = "99591265daf498015499f03913cd3253a57c3ff976ae182f9c4af89fcca4e5ba"
FEATURES = ["lag1", "lag7", "mean7", "weekday", "month"]


def load_train_valid(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA:
        raise ValueError(f"Different source file: {digest}")
    data = pd.read_csv(path, encoding="cp949").dropna(how="all")
    data["date"] = pd.to_datetime(data["수송일자"])
    # Discard the entire holdout before any feature/target construction.
    d = data[(data.date < "2025-11-01") & (data["승하차구분"] == "승차")].copy()
    del data
    d["station"] = d["호선"].astype(str) + "-" + d["역번호"].astype(int).astype(str)
    d["count"] = d["07-08시간대"] + d["08-09시간대"]
    d = d.sort_values(["station", "date"])
    g = d.groupby("station")
    d["lag1"] = g["count"].shift(1)
    d["lag7"] = g["count"].shift(7)
    d["mean7"] = g["count"].transform(lambda x: x.shift(1).rolling(7, min_periods=7).mean())
    d["lag_date"] = g["date"].shift(7)
    d = d[(d.date - d.lag_date).dt.days.eq(7)].dropna(subset=FEATURES[:3]).copy()
    d["weekday"] = d.date.dt.dayofweek
    d["month"] = d.date.dt.month
    train = d[d.date < "2025-09-01"].copy()
    valid = d[d.date >= "2025-09-01"].copy()
    threshold = float(train["count"].quantile(.8))
    assert (len(train), len(valid), threshold) == (64428, 16653, 3890.0)
    assert valid.date.max() == pd.Timestamp("2025-10-31")
    for split in (train, valid):
        split["y"] = (split["count"] >= threshold).astype(int)
    return train, valid, threshold, digest


def ranking_metrics(valid, scores):
    z = valid[["date", "station", "y"]].copy()
    z["score"] = np.asarray(scores)
    z = z.sort_values(["date", "score", "station"], ascending=[True, False, True])
    top = z.groupby("date").head(10)
    assert top.groupby("date").size().eq(10).all()
    return {
        "days": int(top.date.nunique()), "selected": int(len(top)),
        "hits": int(top.y.sum()), "precision_at_10": float(top.y.mean()),
        "recall_at_10": float(top.y.sum() / valid.y.sum())
    }


def classification_metrics(y, pred, scores):
    return {
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "auc": float(roc_auc_score(y, scores))
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    train, valid, threshold, digest = load_train_valid(args.csv)
    old = (valid.lag7 >= threshold).astype(int)
    raw = valid.lag7.to_numpy()
    results = {
        "dataset_sha256": digest,
        "scope": "post-hoc Train/Valid only; no holdout scoring or reselection",
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "pandas": pd.__version__, "scikit_learn": sklearn.__version__},
        "train_n": len(train), "valid_n": len(valid), "valid_positive": int(valid.y.sum()),
        "threshold": threshold,
        "binary_week_ago": {**ranking_metrics(valid, old),
                            **classification_metrics(valid.y, old, old)},
        "rank_week_ago": {**ranking_metrics(valid, raw),
                          **classification_metrics(valid.y, old, raw)}
    }
    print("Baselines evaluated", results["binary_week_ago"], results["rank_week_ago"], flush=True)
    model = HistGradientBoostingClassifier(max_iter=120, max_leaf_nodes=15, random_state=42)
    model.fit(train[FEATURES], train.y)
    x = valid[FEATURES]
    scores = model.predict_proba(x)[:, 1]
    results["boost_refit"] = {**ranking_metrics(valid, scores),
                             **classification_metrics(valid.y, scores >= .5, scores)}
    print("Refit Valid", results["boost_refit"], flush=True)

    # Standard global permutation (across Valid rows), not causal attribution.
    # The scorer uses the same date-grouped ranking and deterministic tie breaker.
    def p10(estimator, X, y):
        return ranking_metrics(valid, estimator.predict_proba(X)[:, 1])["precision_at_10"]

    imp = permutation_importance(model, x, valid.y, scoring={"precision_at_10": p10, "roc_auc": "roc_auc"},
                                 n_repeats=10, random_state=42, n_jobs=1)
    results["permutation_importance"] = {
        metric: [{"feature": name, "mean_drop": float(mean), "std": float(std),
                  "drops": [float(v) for v in row]} for name, mean, std, row in
                 zip(FEATURES, result.importances_mean, result.importances_std, result.importances)]
        for metric, result in imp.items()
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(results, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
