Coffee Roasting Analysis Dashboard

이 프로젝트는 수동으로 기록된 커피 로스팅 데이터를 디지털화하고, 시각적 분석을 제공하는 도구입니다.

주요 기능

RoR (Rate of Rise) 계산: 30초 단위의 온도 변화율을 자동으로 계산합니다.

로스팅 페이즈 분석: 건조(Drying), 마이야르(Maillard), 디벨롭먼트(Development) 구간의 시간과 비율을 산출합니다.

PIML 기초 데이터: 물리적 특성을 고려한 머신러닝(Physics-Informed Machine Learning) 분석을 위한 기초 데이터셋을 형성합니다.

설치 및 실행

Python 환경에서 필요한 라이브러리를 설치합니다:

pip install -r requirements.txt

대시보드를 실행합니다:

/AnaL_Coffee_Roasting.py

데이터 입력 가이드
CSV 파일 형식으로 업로드해야 합니다.
Time, Temp(C), Notes 열이 포함되어야 합니다.


작성자: Pilsun Raphael Yoon (Saemmulter)
