# GEMINI: Project Operations Guide

이 파일은 프로젝트의 실행 방법, 구조, 유지보수를 위한 가이드입니다. 
(GitHub 메인 화면에는 `README.md`로 평가 보고서가 표시됩니다.)

## 📂 프로젝트 구조

- **`README.md`**: (구 REPORT.md) 최종 평가 보고서. GitHub 메인에 노출됨.
- **`GEMINI.md`**: 본 파일. 실행 및 유지보수 가이드.
- **`data/`**: 평가에 사용된 데이터.
  - `input/`: 원본 PDF 파일 (`file1.pdf`).
  - `output/`: 각 도구별 파싱 결과물 (HTML, Markdown, Text).
- **`src/`**: 평가 스크립트.
  - `eval_chat.sh`: 대화 모델(Chat) 정성 평가 (에세이, 논리).
  - `eval_rag.py`: RAG(Needle in a Haystack) 성능 평가 Python 스크립트.

## 🚀 실행 방법

### 0. 사전 요구 사항
- **API Keys**: 다음 환경 변수가 설정되어 있어야 합니다.
  - `UPSTAGE_API_KEY`: Upstage Solar Pro 2 및 Document Parse 용
  - `FRIENDLI_TOKEN`: FriendliAI (Gemma-3, GLM-4, K-EXAONE) 용
  - `OPENAI_API_KEY`: GPT 계열 (GPT-5 Mini 등) 용

### 1. Chat 평가 실행
모델들의 일반적인 대화 능력(에세이 작성, 논리 추론)을 평가합니다.
```bash
cd src
bash eval_chat.sh
```

### 2. RAG 평가 실행
파싱된 HTML 데이터를 Context로 주고, 특정 정보를 추출하는 능력을 평가합니다.
```bash
cd src
python3 eval_rag.py
```

## 📝 참고 사항
- `src/` 내의 스크립트는 `curl` 및 `python3` (subprocess)를 사용하여 다양한 모델 API와 통신합니다.
- 새로운 모델을 추가하려면 `src/eval_rag.py`의 `MODELS` 리스트를 수정하세요.
