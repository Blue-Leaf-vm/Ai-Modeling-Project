"""저장된 Valid 순위·순열 중요도와 기존 Test 혼동행렬을 시각화한다. 모델 실행 없음."""
import argparse
import json
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
p = argparse.ArgumentParser()
p.add_argument("scoreboard", type=Path)
p.add_argument("output_dir", type=Path)
p.add_argument("--followup", type=Path, default=Path(__file__).resolve().parents[1] / "results/valid_followup.json", help="Valid 순열 중요도 집계 JSON")
args = p.parse_args()
args.output_dir.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(args.scoreboard).dropna(subset=["precision_at_10"])
names = {"boost":"HistGradient Boosting","week_ago_rank":"7-day-ago ranking (rule)",
         "forest":"Random Forest","logistic":"Logistic Regression",
         "decision_tree":"Decision Tree (depth 8)","week_ago_binary":"7-day-ago binary (rule)"}
fig, ax = plt.subplots(figsize=(9,4.6), layout="constrained")
bars = ax.barh([names[x] for x in df.method], df.precision_at_10,
               color=["#718096" if g=="baseline" else "#307aaf" for g in df.group])
ax.invert_yaxis()
ax.set_xlim(0,.82)
ax.set_xlabel("Precision@10")
ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.set_title("Additional Valid comparison (61 days, 610 selections)")
for bar, (_, r) in zip(bars, df.iterrows()):
    ax.text(bar.get_width()+.012, bar.get_y()+bar.get_height()/2,
            f"{r.precision_at_10:.3f} ({int(r.hits)}/610)", va="center", fontsize=9)
ax.spines[["top","right"]].set_visible(False)
fig.savefig(args.output_dir/"valid-scoreboard.png", dpi=160)
plt.close(fig)
# 보고서에 기록된 기존 Test 집계값만 시각화한다.
fig, ax = plt.subplots(figsize=(5.6,4.4), layout="constrained")
m = [[12968,202],[40,3443]]
ax.imshow(m,cmap="Blues",vmin=0,vmax=14000)
for i in range(2):
    for j in range(2):
        ax.text(j,i,f"{[['TN','FP'],['FN','TP']][i][j]}\n{m[i][j]:,}",ha="center",va="center",
                color="white" if m[i][j]>7000 else "#152c46",fontsize=16)
ax.set_xticks([0,1],["Negative (0)","Positive (1)"])
ax.set_yticks([0,1],["Negative (0)","Positive (1)"])
ax.set_xlabel("Predicted")
ax.set_ylabel("Actual")
ax.set_title("Recorded Test confusion matrix (threshold 0.5)")
fig.savefig(args.output_dir/"test-confusion-matrix.png",dpi=160)
plt.close(fig)

plt.close(fig)

# 저장된 Valid 순열 중요도(10회 반복)에서 평균 감소 폭과 표준편차를 표시한다.
doc = json.loads(args.followup.read_text(encoding="utf-8"))
rows = sorted(doc["permutation_importance"]["precision_at_10"],
              key=lambda row: row["mean_drop"], reverse=True)
feature_names = {
    "lag1": "Previous day",
    "lag7": "Same weekday last week",
    "mean7": "Previous 7-day mean",
    "weekday": "Weekday",
    "month": "Month",
}
means = [row["mean_drop"] * 100 for row in rows]
stds = [row["std"] * 100 for row in rows]
fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
bars = ax.barh([feature_names[row["feature"]] for row in rows], means,
               xerr=stds, capsize=4,
               color=["#2563eb"] + ["#94a3b8"] * (len(rows) - 1))
ax.invert_yaxis()
ax.set_xlim(0, max(m + e for m, e in zip(means, stds)) * 1.14)
ax.set_xlabel("Mean decrease in Precision@10 (percentage points)")
ax.set_title("Validation permutation importance (10 repeats)")
for bar, mean, std in zip(bars, means, stds):
    ax.text(mean + std + .3, bar.get_y() + bar.get_height()/2,
            f"{mean:.2f}", va="center")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(args.output_dir / "valid-permutation-importance.png", dpi=150)
plt.close(fig)
