# 모델 실행

저장소 루트에서 가상환경을 만들고 model/requirements.txt의 의존성을 설치합니다. 기본 학습은 합성 학습 세트 160건과 검증 세트 48건을 사용합니다.

    python -m model.train

KLUE-RoBERTa Base의 모델 리비전과 토크나이저는 model/encoder.py에 고정돼 있습니다. 인코더는 CPU에서 동결한 상태로 실행합니다.

## 분류기 저장

학습한 선형 분류기를 나중에 사용하려면 새 파일 경로를 지정합니다. 아래의 .venv는 이미 만든 가상환경 디렉터리입니다.

    python -m model.train --head-output .venv/pii-head.safetensors

분류기 파일에는 선형 가중치와 호환되는 인코더 리비전·BIO 태그 정보가 들어갑니다. 같은 경로의 기존 파일은 보존됩니다.

## 문서의 탐지 구간 확인

합성 문서를 입력하면 유형과 문자 위치를 JSON으로 출력합니다. 오프셋은 Python 문자열의 문자 위치이며 끝 위치는 구간에 포함되지 않습니다.

    printf '담당자: 가람샘\n' | python -m model.predict --head .venv/pii-head.safetensors

파일을 사용하려면 --input 경로를 지정합니다. 인코더의 토큰 한도를 넘는 문서는 더 짧게 나눠 입력합니다.

탐지된 위치를 실제로 가려 보려면 --mask를 추가합니다. 감지한 구간을 [PERSON_1] 같은 태그로 바꾸고 나머지 문자는 보존합니다. 감지에서 빠진 내용은 결과에 남을 수 있으므로 합성 문서로 확인합니다.

## 저장한 분류기 평가

    python -m model.evaluate_head --head .venv/pii-head.safetensors --split test

기본 테스트 세트는 합성 문서 80건입니다. --split validation으로 검증 세트 48건을 선택할 수 있습니다. 결과에는 분할 해시, 유형별 정확 스팬 점수, 미마스킹·과마스킹 문자 수와 음성 대조군 집계가 포함됩니다.
