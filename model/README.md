# 모델 실행

저장소 루트에서 가상환경을 만들고 model/requirements.txt의 의존성을 설치합니다. 기본 학습은 합성 학습 세트 160건과 검증 세트 48건을 사용합니다.

    python -m model.train

KLUE-RoBERTa Base의 모델 리비전과 토크나이저는 model/encoder.py에 고정돼 있습니다. 인코더는 CPU에서 동결한 상태로 실행합니다.
