"""안내서의 4개 모델 비교와 임계값 실험을 위한 Valid 전용 코드."""
import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from ridership_valid_followup import load_train_valid, ranking_metrics, classification_metrics, FEATURES


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    train, valid, threshold, digest = load_train_valid(args.csv)
    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    # 기준선은 모델 학습 전 평가한다.
    rows = []
    def record(name, group, score, decision):
        rows.append({"method": name, "group": group,
                     **classification_metrics(valid.y, decision, score),
                     **ranking_metrics(valid, score)})
    binary = (valid.lag7 >= threshold).astype(int).to_numpy()
    record("week_ago_binary", "baseline", binary, binary)
    record("week_ago_rank", "baseline", valid.lag7.to_numpy(), binary)
    zero = np.zeros(len(valid))
    rows.append({"method": "none", "group": "baseline",
                 **classification_metrics(valid.y, zero, zero),
                 "days": int(valid.date.nunique()), "selected": 0, "hits": 0,
                 "precision_at_10": None, "recall_at_10": 0.0})
    # 동일 날짜 구간에서 4개 모델을 비교한다.
    num = ["lag1", "lag7", "mean7"]
    cat = ["station", "weekday", "month"]
    models = {
        "logistic": make_pipeline(
            ColumnTransformer([("n", StandardScaler(), num),
                               ("c", OneHotEncoder(handle_unknown="ignore"), cat)]),
            LogisticRegression(max_iter=1500, random_state=42)),
        "forest": RandomForestClassifier(n_estimators=100, max_depth=12, min_samples_leaf=15,
                                         random_state=42, n_jobs=2),
        "boost": HistGradientBoostingClassifier(max_iter=120, max_leaf_nodes=15, random_state=42),
        "decision_tree": DecisionTreeClassifier(max_depth=8, min_samples_leaf=1, random_state=42)
    }
    boost_score = None
    for name, model in models.items():
        cols = num + cat if name == "logistic" else FEATURES
        x, v = train[cols].copy(), valid[cols].copy()
        if name == "logistic":
            # 최초 코드와 동일하게 요일·월을 문자열 범주로 처리한다.
            for frame in (x, v):
                frame["weekday"] = frame["weekday"].astype(str)
                frame["month"] = frame["month"].astype(str)
        model.fit(x, train.y)
        score = model.predict_proba(v)[:, 1]
        record(name, "model", score, score >= .5)
        print(name, rows[-1], flush=True)
        if name == "boost":
            boost_score = score
    table = pd.DataFrame(rows)
    table["rank"] = table.precision_at_10.rank(method="min", ascending=False).astype("Int64")
    table = table.sort_values(["rank", "method"], na_position="last")
    table[["rank","method","group","precision","recall","f1","auc","precision_at_10",
           "days","selected","hits","recall_at_10"]].to_csv(output / "scoreboard.csv", index=False)
    threshold_rows = []
    for cut in [.3, .5, .7]:
        pred = boost_score >= cut
        threshold_rows.append({"threshold": cut, "predicted_positive": int(pred.sum()),
                               **classification_metrics(valid.y, pred, boost_score)})
    (output / "valid_thresholds.json").write_text(json.dumps({
        "scope": "post-hoc Valid only; not used to select or re-evaluate Test",
        "sha256": digest, "scikit_learn": sklearn.__version__,
        "rows": threshold_rows}, ensure_ascii=False, indent=2) + "\n")
    print(table.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
