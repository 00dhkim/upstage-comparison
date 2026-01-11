# 업스테이지 제품 평가 보고서

## 1. 결론 (Executive Summary)
**"복잡한 표가 포함된 문서의 RAG 구축 시, Upstage Document Parse와 Solar Pro 2의 조합이 가장 강력합니다."**

1.  **Parsing**: **Upstage**가 유일하게 다단 표 구조와 한글을 완벽하게 인식하여 논리적인(Semantic) HTML로 변환했습니다. (경쟁사 모두 실패 또는 미흡)
2.  **RAG**: **Solar Pro 2**는 **25,000자**에 달하는 긴 문맥 속에서도 HTML 태그로 구조화된 정보를 정확히 해석하여, 계층 구조가 있는 복잡한 질의(계정과목-세분코드 관계)를 완벽하게 답변했습니다.

---

## 2. 상세 평가 결과

### 2.1 파싱 (Parsing) 품질
`file1.pdf`의 **복잡한 한글 회계 계정과목 표**를 대상으로 비교 평가했습니다.

| 제품 | 멀티 컬럼(표) 처리 | 출력 형태 | RAG 적합성 |
| :--- | :--- | :--- | :--- |
| **Upstage** | **최우수 (★)**. 완벽한 HTML Table 변환. | **Semantic HTML**. | **최상**. DB화 및 구조적 질의 가능. |
| **Sionic** | **보통**. 표를 평문 서술형으로 풀어서 변환. | Markdown (Narrative). | **상**. 문맥 이해엔 좋으나 구조 상실. |
| **NotebookLM** | **미흡**. 텍스트만 추출, 표 구조 상실. | Plain Text. | **중**. 단순 키워드 검색만 가능. |
| **Unstructured** | **실패**. 한글 깨짐 및 레이아웃 붕괴. | Broken HTML. | **불가**. |

### 2.2 RAG 문맥 검색 능력 (Needle in a Haystack)
**[테스트 조건]**: 파싱된 **HTML 표 데이터**를 **약 2.5만 자**의 무관한 텍스트(노이즈) 속에 숨기고, 계층 구조를 파악해야 알 수 있는 정보("국내여비의 계정과목 코드는?")를 질의함.

| 모델 | 결과 | 분석 |
| :--- | :--- | :--- |
| **Solar Pro 2** | **성공 (Perfect)** | 상위 코드(`61047`)와 하위 항목(`국내여비`)의 관계를 HTML `rowspan` 구조를 통해 정확히 파악하고 출처까지 제시함. |
| **Gemma 3** | **부분 성공** | 정답(`국내여비`)은 찾았으나, 상위 계정 코드와의 연관성을 놓침. |
| **K-EXAONE-236B-A23B** | **부분 성공** | Reasoning 과정을 통해 관련 정보를 찾았으나, 상위 코드(`61047`)를 놓치고 세분 코드(`02`)만 답변함. |

### 2.3 RAG 테스트 입력/출력 예시

**입력 (Context 내 삽입된 HTML)**:
```html
<td rowspan="32">61047</td>
<td rowspan="2">01</td>
<td>조사활동비(403,723)</td>
...
<td>02</td>
<td>국내여비</td> <!-- 61047의 하위 항목임이 Rowspan으로 표현됨 -->
```

**모델별 답변**:
- **Solar Pro 2**:
  > "국내여비의 계정과목은 **61047**이며, 세분 코드는 **02**입니다."
- **Gemma 3 27B**:
  > "02, 국내여비" (상위 코드 누락)
- **K-EXAONE-236B-A23B**:
  > "국내여비의 계정과목은 **국내여비**이며, 계정 코드는 **02**입니다." (계정코드 오답)

> [!NOTE]
> API로 모델을 제공하지 않는 네이버클라우드의 HyperCLOVAX-SEED-Think-32B, SKT의 A.X-K1, NC AI의 VAETKI는 비교군에서 제외했습니다.

## 3. 기타 실패 사례 (Known Issues)
제품 사용 과정에서 식별된 연동 및 UI 오류 사례입니다.

### 3.1 OpenCode 연동 실패
- **증상**: OpenCode 제품에 `Solar Pro 2` 모델을 연동 시도했으나 모델을 인식하지 못함.
- **에러 메시지**:
  > You've requested an invalid path. Please check our dashboard page for a list of all available API endpoints (https://console.upstage.ai/docs/getting-started)

### 3.2 Playground Document Parsing 오류
- **증상**: 웹 콘솔(Playground)에서 PDF 파일 업로드 시 파싱 실패.
- **에러 메시지**:
  > There was a problem fetching the results. Please try again later.


