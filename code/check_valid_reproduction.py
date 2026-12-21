"""재현된 Valid 결과를 기존 집계와 비교한다. 모델 및 Test 실행 없음."""
import csv
import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "reports/private"

def compare(a, b, path=""):
    if isinstance(a, dict):
        if not isinstance(b, dict) or a.keys() != b.keys():
            raise ValueError(f"{path}: field mismatch")
        for key in a:
            compare(a[key], b[key], path + "." + key)
    elif isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            raise ValueError(f"{path}: row count mismatch")
        for i, pair in enumerate(zip(a, b)):
            compare(*pair, path=f"{path}[{i}]")
    elif isinstance(a, float):
        if not isinstance(b, (int, float)) or not math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-10):
            raise ValueError(f"{path}: {a} != {b}")
    elif a != b:
        raise ValueError(f"{path}: {a} != {b}")

def read_scoreboard(path):
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for key in ["rank", "days", "selected", "hits"]:
            row[key] = int(row[key]) if row[key] != "" else None
        for key in ["precision", "recall", "f1", "auc", "precision_at_10", "recall_at_10"]:
            row[key] = float(row[key]) if row[key] != "" else None
    return sorted(rows, key=lambda x: x["method"])

pairs = [
    (root / "scoreboard.csv", out / "scoreboard/scoreboard.csv"),
    (root / "results/valid_thresholds.json", out / "scoreboard/valid_thresholds.json"),
    (root / "results/valid_ceiling.json", out / "valid_ceiling.json"),
    (root / "results/valid_followup.json", out / "valid-followup.json"),
]
failed = False
for expected, actual in pairs:
    try:
        if expected.suffix == ".csv":
            a, b = read_scoreboard(expected), read_scoreboard(actual)
        else:
            a = json.loads(expected.read_text(encoding="utf-8"))
            b = json.loads(actual.read_text(encoding="utf-8"))
            # 환경 메타데이터는 별도 출력하며 수치 일치 검사 대상에서는 제외한다.
            for key in ["environment", "scikit_learn"]:
                if key in a or key in b:
                    print(f"  {key}: expected={a.pop(key,None)}, actual={b.pop(key,None)}")
        compare(a, b, str(expected.name))
        exact = expected.read_bytes() == actual.read_bytes()
        print(f"PASS {expected.name}: {'byte-identical' if exact else 'values match (within tolerance)'}")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"FAIL {expected.name}: {exc}")
        failed = True
sys.exit(1 if failed else 0)
