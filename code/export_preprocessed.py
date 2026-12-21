"""Train/Valid 전처리 결과를 CSV로 저장한다. Test 행은 생성하지 않는다."""
import argparse
import hashlib
import json
from pathlib import Path

from ridership_valid_followup import FEATURES, load_train_valid


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    train, valid, threshold, digest = load_train_valid(args.csv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    # count와 y는 정답 정보이며 모델 입력 특징이 아니다.
    columns = ["date", "station", *FEATURES, "count", "y"]
    manifest = {
        "scope": "Train/Valid only; no Test rows exported",
        "source_sha256": digest,
        "threshold": threshold,
        "columns": columns,
        "features": FEATURES,
        "logistic_features": ["lag1", "lag7", "mean7", "station", "weekday", "month"],
        "target_only_columns": ["count", "y"],
        "splits": {},
    }
    for name, frame in [("train", train), ("valid", valid)]:
        path = args.output_dir / f"{name}.csv"
        frame[columns].to_csv(path, index=False, encoding="utf-8",
                              date_format="%Y-%m-%d", lineterminator="\n")
        manifest["splits"][name] = {
            "rows": len(frame),
            "positive": int(frame.y.sum()),
            "first_date": frame.date.min().strftime("%Y-%m-%d"),
            "last_date": frame.date.max().strftime("%Y-%m-%d"),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    (args.output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
