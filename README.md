# 제출용 자료: 다음 날 오전 지하철 고수요 역 예측

## 구성

- `report.md`: 제출용 간결한 본문.
- `appendix.md`: 실행 환경, 최초 결과, AI 작업 로그 및 지침 전문. 본문과 함께 제출.
- 제출자 정보: 학번·이름·제출일·GitHub 주소는 직접 입력한다. AI 도구명은 학생이 알려준 ChatGPT 6.2 Sol로 기재했다.
- `figures/`: 보고서의 탐색 그래프 2개, 순위 막대그래프, 과적합 그래프, 혼동행렬, 추가 Valid 순열 중요도 그래프. `report.md`와 폴더 구조를 함께 유지한다.
- `scoreboard.csv`: 추가 Valid 기준선 및 모델 4개 순위표.
- `topic-card.md`, `data-card.md`: 안내서 확인 후 정리한 카드.
- `cross-reproduction.md`: 서로의 프로젝트를 실행하는 교차 재현 절차 및 확인란.
- `results/`: 추가 Valid 실험의 집계 및 학생 예상 기록.
- `code/`: 실험 및 검증 코드. `requirements-followup.txt`는 후속 실험 환경이다.
- `history/`: 정리 전 작업 지침과 최초 환경 기록(참고용).
- `ai_log.md`, `CLAUDE.md`: 보고서 부록에 수록한 작업 기록과 지침.
- `FINAL_TEST_ALREADY_EVALUATED`: 기존 Test가 평가·재현되었음을 알리고 Test 스크립트의 의도치 않은 재실행을 차단하는 표식이다.

원본 CSV, API 키, API 응답, 개별 역 예측값과 Test 결과 JSON은 이 폴더에 포함하지 않는다. 2026-12-21 확인한 서울 열린데이터광장 파일·시트 페이지와 공공데이터포털의 이용허락범위는 모두 제한 없음으로 표시되었다. 원본 CSV는 포함하지 않으며 공식 페이지에서 확보한다.

- [서울 열린데이터광장 파일](https://data.seoul.go.kr/dataList/OA-12921/F/1/datasetView.do)
- [공공데이터포털](https://www.data.go.kr/data/15048032/fileData.do)

## 환경과 데이터 준비

최초 실험은 Python 3.12.13에서 수행했다. 최초 환경 기록은 `history/original-environment/`에 보관했다. 아래 실행은 후속 환경(Python 3.12.16)을 사용한다. 프로젝트 최상위 폴더에서:

```sh
uv venv --python 3.12.16 .venv-followup
# macOS/Linux
source .venv-followup/bin/activate
# Windows PowerShell: .venv-followup\Scripts\Activate.ps1
uv pip install -r requirements-followup.txt
uv pip check
mkdir -p data/private/raw reports/private/figures
```

Windows PowerShell에서는 마지막 줄 대신 `New-Item -ItemType Directory -Force data/private/raw,reports/private/figures`를 실행한다.

서울교통공사 제공 `서울교통공사_역별 일별 시간대별 승하차인원_20251231.csv` 원본을 준비해 `data/private/raw/station-ridership-2025.csv`라는 이름으로 둔다. 인코딩은 CP949이며 파일 내용을 편집하지 않는다. 원본 SHA-256은 다음과 같다.

```text
99591265daf498015499f03913cd3253a57c3ff976ae182f9c4af89fcca4e5ba
```

Linux에서는 `sha256sum data/private/raw/station-ridership-2025.csv`, macOS에서는 `shasum -a 256 data/private/raw/station-ridership-2025.csv`로 대조할 수 있다. Windows PowerShell에서는 `Get-FileHash data/private/raw/station-ridership-2025.csv -Algorithm SHA256`으로 확인할 수 있다. SHA가 다르면 같은 데이터라고 가정하지 않는다. `data/`, `reports/`, `.env`와 가상환경은 `.gitignore`에 포함되어 있다. 원본 데이터는 외부에 임의로 게시하지 않는다.

## 전처리 파일 생성

```sh
python code/export_preprocessed.py data/private/raw/station-ridership-2025.csv reports/private/preprocessed
```

Train과 Valid의 CSV 및 생성 내역(manifest.json)을 저장한다. `count`와 `y`는 정답 정보이므로 모델 입력에 포함하지 않는다. 제출용 `results/preprocessing_manifest.json`에서 행수·기간·해시를 비교할 수 있다. 원본과 개별 행은 공개 저장소에 올리지 않는다. Test 전처리 파일은 새로 만들지 않는다.

## Train 그래프와 과적합 실험

아래 명령은 Test 점수를 계산하지 않는다. 먼저 위 데이터·폴더를 준비해야 하며, 생성 결과는 `reports/private/`에 남는다.

```sh
python code/ridership_eda.py
python code/ridership_overfit.py
```

제출용 `figures/`의 탐색·과적합 그래프는 최초 환경에서 생성했다. 위 명령은 기존 제출용 그래프를 바꾸지 않는다. 최초 환경과 라이브러리 버전이 다르므로 그림이나 수치가 완전히 동일하다고 가정하지 않는다.

## 최종 Test와 별도 재현

선정 모델로 최종 성능 평가를 1회 수행하고, 동일 설정의 결과 재현을 위해 별도로 1회 실행했다(총 2회). 안내서의 최종 평가 1회 원칙을 고려해 모델 개선을 위한 재평가와 감사용 재현을 구분한다. 재현 결과를 근거로 모델을 재선택하거나 튜닝하지 않았다. 재현 실행을 1회 제한의 예외로 인정하는지는 교사의 판단에 따른다. 최초 목록이 없으므로 재현 목록이 원래 목록과 행별로 같은지는 입증되지 않았다. 재현 목록과 상세 결과는 원래 프로젝트의 `reports/private/reproduction-20261220/`에만 보관된다.

`code/ridership_experiment.py`는 전체 모델을 다시 학습하고 **Test까지 재평가하는 코드**다. 이 제출용 폴더에서는 표식 때문에 실행을 중단한다. 제출본 및 교차 재현에서는 차단 표식을 유지한다. 기존 Test 집계값은 보고서에서 확인하며 재평가를 하지 않는다. 실제 배포 성능은 전일 자료의 제공 시점이 확인된 뒤 새로운 기간으로 평가해야 한다.


## 추가 Train/Valid 실험

기존 Test를 다시 평가하지 않는 별도 스크립트와 집계 결과는 `code/ridership_valid_followup.py`, `results/valid_followup.json`에 있다. 원본 SHA-256을 확인하고 11월 1일 이후의 행을 모든 특징·정답 계산 전에 제외한다. 기존 0/1 규칙과 사용자 선택 규칙(7일 전 승차량 상위 10곳), 동일 설정의 부스팅 재학습 및 순열 중요도를 비교한다.

추가 실험은 Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, Matplotlib 3.10.8에서 실행했다. 최초 환경과 다르므로 이를 별도 후속 결과로 구분한다.

```sh
# 위에서 만든 후속 가상환경에서 실행
python code/ridership_valid_followup.py data/private/raw/station-ridership-2025.csv reports/private/valid-followup.json
python code/ridership_scoreboard.py data/private/raw/station-ridership-2025.csv reports/private/scoreboard
python code/render_submission_figures.py reports/private/scoreboard/scoreboard.csv reports/private/figures --followup reports/private/valid-followup.json
python code/ridership_valid_ceiling.py data/private/raw/station-ridership-2025.csv reports/private/valid_ceiling.json
python code/check_valid_reproduction.py reports/private
```

제출된 집계 결과와 그래프를 덮어쓰지 않으며, Test를 새로 평가하거나 모델을 다시 선택하지 않는다.

주의: 최초 Test의 상세 예측·원본 결과 JSON은 현재 제출 사본에서 확인할 수 없으므로 보고서에 기록된 기존 Test 수치를 재현 실행 없이 검산할 수 있는 범위에서만 제시하였다. 위 추가 Valid 실험은 Test를 평가하지 않는다. 교차 재현은 Valid 결과의 일치를 확인하되 라이브러리 버전 차이를 구분한다.

## 제출 전 확인

학번·이름·제출일·GitHub 주소를 작성하고 직접 해석 부분을 확인한다. 교차 재현은 동료가 내 프로젝트를 실행하고 내가 동료 프로젝트를 실행하는 두 방향으로 진행해야 하며, 추가 Valid 순위표를 위 명령으로 생성해 제출된 scoreboard.csv와 비교한다. 별도 작업 폴더와 가상환경에서 네 가지 Valid 결과 파일의 완전 일치를 AI가 확인했다. 최초 격리 환경 검증에서는 PyPI 접근 제한으로 설치 패키지를 복사했다. 이후 빈 가상환경에서 PyPI 신규 설치(17개 패키지)와 의존성 검사를 성공했고, Valid 결과 파일 4개가 다시 바이트 단위로 일치했다. 동료 재현은 아직 미완료다. 상세 기록은 results/reproduction_audit.json, 교차 재현 절차는 cross-reproduction.md에 있다. 최종 평가와 감사용 재현은 별도로 기록했으며, 교차 재현에서는 Test를 다시 실행하지 않는다.

추가 상한 점검은 날짜별 양성 개수를 이용한 사후 분석이다. Test를 다시 열어 점수를 계산하지 않았고 모델을 재선정하지 않았다. Valid의 최대 Precision@10은 425/610으로 확인되었다.

마지막 수정 후 빈 환경에서 신규 설치, 전처리 CSV 2개와 manifest의 반복 생성, 기존 Valid 결과 4개 일치 및 그림 6개 생성까지 다시 확인했다. 전처리 CSV는 별도 제출용으로 제공하며 프로젝트 ZIP에는 생성 코드와 manifest만 포함한다.
# Ai-Modeling-Project
