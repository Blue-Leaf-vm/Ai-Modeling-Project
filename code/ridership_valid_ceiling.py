"""날짜별 양성 수로 고정 K=10의 이론적 상한을 계산한다. Test 평가 없음."""
import argparse
import json
from pathlib import Path
from ridership_valid_followup import load_train_valid

def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    train, valid, threshold, digest = load_train_valid(args.csv)
    k = 10
    daily = valid.groupby("date")["y"].sum()
    maximum = daily.clip(upper=k)
    # 사람이 정한 같은 요일 규칙의 점수가 매일 상한에 도달하는지 확인한다.
    top = valid.sort_values(["date", "lag7", "station"], ascending=[True, False, True]).groupby("date").head(k)
    hits = top.groupby("date")["y"].sum()
    assert len(daily) == 61 and top.groupby("date").size().eq(k).all()
    result = {
        "scope": "Valid only, retrospective upper bound, no Test evaluation",
        "sha256": digest,
        "k": k,
        "threshold": threshold,
        "days": int(len(daily)),
        "days_zero": int(daily.eq(0).sum()),
        "days_one_to_nine": int(daily.between(1,9).sum()),
        "days_at_least_ten": int(daily.ge(k).sum()),
        "positives_on_days_below_ten": int(daily[daily.lt(k)].sum()),
        "valid_positives": int(daily.sum()),
        "selected": int(k*len(daily)),
        "maximum_hits": int(maximum.sum()),
        "maximum_precision_at_10": float(maximum.sum()/(k*len(daily))),
        "maximum_recall_at_10": float(maximum.sum()/daily.sum()),
        "human_rank_hits": int(hits.sum()),
        "human_rank_days_at_maximum": int(hits.eq(maximum).sum()),
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__ == "__main__":
    main()
