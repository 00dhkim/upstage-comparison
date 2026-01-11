# Upstage Product Evaluation: Chat & Document Parse

이 저장소는 **Upstage**의 주요 AI 제품(`Document Parse`, `Solar Pro 2`)을 경쟁사 제품과 비교 평가한 프로젝트입니다.

## 📂 프로젝트 구조

- **`REPORT.md`**: 최종 평가 보고서 (Parsing 품질, Chat 성능, RAG 평가).
- **`data/`**: 평가에 사용된 데이터.
  - `input/`: 원본 PDF 파일.
  - `output/`: 각 도구별 파싱 결과물 (HTML, Markdown, Text).
- **`src/`**: 평가를 위해 작성된 스크립트.
  - `eval_chat.sh`: 대화 모델(Chat) 정성 평가 (에세이, 논리).
  - `eval_rag.py`: RAG(Needle in a Haystack) 성능 평가 Python 스크립트.

## 🚀 실행 방법

### 1. Chat 평가
```bash
# API Key 설정 필요 (UPSTAGE_API_KEY, FRIENDLI_TOKEN, OPENAI_API_KEY)
cd src
bash eval_chat.sh
```

### 2. RAG 평가
```bash
# Python 환경 설정 필요 (requests 모듈)
cd src
python3 eval_rag.py
```

## 📊 주요 결과 요약
- **Upstage Document Parse**는 복잡한 표 구조를 유일하게 정확한 HTML로 변환했습니다.
- **Solar Pro 2**는 긴 문맥(Long Context)과 복잡한 구조화된 데이터(HTML)를 가장 잘 이해하여 RAG에 최적화된 성능을 보였습니다.
