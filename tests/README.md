# 로컬 테스트

Python 3.10 이상과 Node.js 18 이상을 설치한 뒤 저장소 루트에서 실행합니다.

    python3 tests/run.py

이 명령은 합성 데이터 생성·BIO 채점, 브라우저 마스킹 규칙과 정적 페이지 테스트를 모두 실행합니다. 테스트는 표준 라이브러리만 사용하며 모델 다운로드 없이 실행됩니다.

각 묶음을 따로 실행하려면 아래 명령을 사용합니다.

    python3 -m unittest discover -s tests
    node --test tests/masking.test.mjs
