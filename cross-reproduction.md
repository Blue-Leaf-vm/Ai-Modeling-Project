# 6차시 교차 재현 기록

동료가 내 제출 ZIP을 별도 폴더에서 풀고 원본 CSV를 준비하여 추가 Valid 결과를 재현한다. 나도 동료 프로젝트의 실행 안내에 따라 동료 결과를 재현하고 기록한다. 아래 절차는 Test를 다시 평가하지 않는다. 원래 Test 재현 차단 표식은 삭제하지 않는다.

## 1. 환경 및 데이터 준비

- Python 3.12.16 또는 사용 가능한 Python 3.12, uv 설치.
- 원본 CSV의 이름과 SHA-256은 README 참조. `data/private/raw/station-ridership-2025.csv`로 복사한다.
- 프로젝트 최상위 폴더에서 시작한다. 최초 실험용 환경 기록과 후속 환경을 섞지 않기 위해 이번 교차 재현은 아래 후속 환경만 설치한다.

```sh
uv venv --python 3.12.16 .venv-followup
# macOS/Linux
source .venv-followup/bin/activate
# Windows PowerShell에서는 위 대신 .venv-followup\Scripts\Activate.ps1
uv pip install -r requirements-followup.txt
uv pip check
```

Python 3.12.16을 설치할 수 없다면 사용한 Python 버전을 기록하고 `uv venv --python 3.12 .venv-followup`으로 시도한다. 설치 실패는 실패한 사실을 기록한다.

## 2. 실행

터미널에서 아래 명령을 순서대로 실행한다. 보고서의 기존 결과를 덮어쓰지 않는다.

```sh
python code/export_preprocessed.py data/private/raw/station-ridership-2025.csv reports/private/preprocessed
python code/ridership_valid_ceiling.py data/private/raw/station-ridership-2025.csv reports/private/valid_ceiling.json
python code/ridership_scoreboard.py data/private/raw/station-ridership-2025.csv reports/private/scoreboard
python code/ridership_valid_followup.py data/private/raw/station-ridership-2025.csv reports/private/valid-followup.json
python code/check_valid_reproduction.py reports/private
```

전처리 manifest의 행수, 기간, 해시를 results/preprocessing_manifest.json과 비교한다. 네 결과 파일의 PASS 여부를 확인한다. 수치 비교는 매우 작은 부동소수점 차이를 허용하고, 정수 건수와 순위 및 해시는 정확히 일치해야 한다. 라이브러리 버전 차이는 별도로 기록한다.

## 3. 동료가 내 프로젝트를 실행한 기록

| 항목 | 확인 내용 |
|---|---|
| 확인한 학생 / 날짜 | |
| OS / Python 버전 | |
| 패키지 설치 성공 여부 | |
| 원본 SHA-256 일치 | |
| 순위표 PASS/FAIL | |
| 임계값 결과 PASS/FAIL | |
| 상한 결과 PASS/FAIL | |
| 순열 중요도 결과 PASS/FAIL | |
| 오류 또는 차이가 발생한 이유 | |
| 확인한 학생의 의견 | |

핵심 수치: Valid 61일, 610건 선정, 최대 포착 가능한 양성 425건(Precision@10 0.6967). 부스팅과 7일 전 승차량 순위 규칙 모두 425건. 원본 자료·실행 환경이 다르면 이유를 기록한다.

위 확인란은 아직 작성되지 않았다. AI가 수행한 격리 환경 재현과 이후 신규 설치·재현 성공은 `results/reproduction_audit.json`에 기록했으며 동료 확인을 대신하지 않는다.

## 4. 내가 동료 프로젝트를 실행한 기록

동료가 제공한 프로젝트 안내를 따르고, 데이터와 패키지 버전 및 실행 명령을 확인한다. 동료 프로젝트에도 Test 평가 제한이 있다면 그대로 따른다.

| 항목 | 확인 내용 |
|---|---|
| 동료 이름 / 프로젝트 주소 / 날짜 | |
| OS / Python 및 패키지 버전 | |
| 데이터 버전 및 설치 성공 여부 | |
| 실행한 명령 | |
| 기대 결과 / 실제 결과 | |
| 차이·오류 및 원인 | |
| 내가 작성한 의견 | |

두 방향의 실습 모두 아직 미완료다. 직접 실행한 뒤 기록한다.
