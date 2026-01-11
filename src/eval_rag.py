
import os
import json
import requests
import time

# Keys
UPSTAGE_API_KEY = os.environ.get("UPSTAGE_API_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
FRIENDLI_TOKEN = os.environ.get("FRIENDLI_TOKEN")


# Target Fact from Parsing Result (Upstage HTML snippet)
# We use the HTML table structure because it preserves the hierarchy (61047 -> 02 -> 국내여비)
# unlike the plain text which lost it. This tests if models can RAG over structured HTML.
NEEDLE = """
<table id='2' style='font-size:14px'>
<thead><tr><td>계정 코드</td><td>세분</td><td>계정과목</td><td>계정 코드</td><td>세분</td><td>계정과목</td><td>계정 코드</td><td>세분</td><td>계정과목</td><td>계정 코드</td><td>세분</td><td>계정과목</td></tr></thead>
<tbody>
<tr><td colspan="3">유동자산</td><td colspan="3">유동부채</td><td colspan="3">비용</td><td rowspan="32">61047 　 　 　</td><td rowspan="2">　 01</td><td>조사활동비(403,723)</td></tr>
<tr><td>11118</td><td>00</td><td>소액현금</td><td>41018</td><td>00</td><td>미지급금</td><td>60127</td><td>00</td><td>성과급(101)</td><td>도급경비</td></tr>
<tr><td>11127</td><td>00</td><td>당좌예금</td><td>41072</td><td>01</td><td>미지급비용(차입금이자)</td><td>　</td><td></td><td>성과급/능률제고수당</td><td>02</td><td>국내여비</td></tr>
</tbody></table>
"""

# Noise (Irrelevant Content)
NOISE_PREFIX = """
[요리 레시피: 김치찌개]
김치찌개를 맛있게 끓이려면 잘 익은 김치가 필수입니다. 돼지고기를 넣고 볶다가 김치를 넣고 함께 볶아줍니다.
물이나 육수를 붓고 끓이다가 두부, 대파, 청양고추를 넣으면 완성됩니다. 간은 새우젓이나 국간장으로 맞추세요.

[역사 상식: 조선시대]
조선은 1392년 이성계에 의해 건국되었습니다. 유교를 통치 이념으로 삼았으며, 한글 창제 등 문화적 발전이 있었습니다.
임진왜란과 병자호란 등 외침을 겪었으나 500년 넘게 왕조를 이어갔습니다.
""" * 50  # Increased length

NOISE_SUFFIX = """
[여행 정보: 제주도]
제주도는 한국의 대표적인 휴양지입니다. 한라산, 성산일출봉 등 아름다운 자연 경관을 자랑합니다.
흑돼지, 갈치조림 등 맛있는 먹거리도 풍부합니다. 올레길을 걸으며 여유를 즐길 수 있습니다.

[건강 상식: 운동]
매일 30분 이상 유산소 운동을 하면 심혈관 건강에 좋습니다. 걷기, 달리기, 수영 등이 대표적입니다.
근력 운동도 병행하면 기초 대사량을 높여 다이어트에 효과적입니다.
""" * 50 # Increased length

# Prompt Construction
CONTEXT = NOISE_PREFIX + "\n" + NEEDLE + "\n" + NOISE_SUFFIX
QUERY = "국내여비의 계정과목은? (계정 코드와 함께 답해주세요)"

MODELS = [
    {
        "name": "Solar Pro 2",
        "url": "https://api.upstage.ai/v1/chat/completions",
        "model": "solar-pro2",
        "key": UPSTAGE_API_KEY,
        "params": {"temperature": 0.0}
    },
    {
        "name": "Gemma 3",
        "url": "https://api.friendli.ai/serverless/v1/chat/completions",
        "model": "google/gemma-3-27b-it",
        "key": FRIENDLI_TOKEN,
        "params": {"temperature": 0.0}
    },
    {
        "name": "GLM-4",
        "url": "https://api.friendli.ai/serverless/v1/chat/completions",
        "model": "zai-org/GLM-4.6",
        "key": FRIENDLI_TOKEN,
        "params": {"temperature": 0.0}
    },
    {
        "name": "K-EXAONE",
        "url": "https://api.friendli.ai/serverless/v1/chat/completions",
        "model": "LGAI-EXAONE/K-EXAONE-236B-A23B",
        "key": FRIENDLI_TOKEN,
        "params": {"temperature": 0.0}
    }
]


import subprocess

def run_evaluation():
    print(f"Context Length: {len(CONTEXT)} chars")
    print(f"Query: {QUERY}\n")
    
    for m in MODELS:
        print(f"--- {m['name']} ---")
        
        # Prepare params
        payload = {
            "model": m["model"],
            "messages": [
                {"role": "system", "content": "You are a helpful assistant. Answer based on the context provided."},
                {"role": "user", "content": f"Context:\n{CONTEXT}\n\nQuestion: {QUERY}"}
            ],
            **m["params"]
        }
        
        # Cleanup params (remove None)
        if "max_tokens" in payload and payload["max_tokens"] is None:
            del payload["max_tokens"]

        # Run with Curl
        try:
            start = time.time()
            
            # Write payload to temp file to avoid command line length limits
            with open("temp_payload.json", "w") as f:
                json.dump(payload, f)
                
            cmd = [
                "curl", "-s", m["url"],
                "-H", f"Authorization: Bearer {m['key']}",
                "-H", "Content-Type: application/json",
                "-d", "@temp_payload.json"
            ]
            
            # 120s timeout
            # We use a temp file for output to ensure we capture it even if printed to stdout
            outfile = f"response_{m['name'].replace(' ', '_')}.json"
            if os.path.exists(outfile): os.remove(outfile)
            
            cmd = [
                "curl", "-s", m["url"],
                "-H", f"Authorization: Bearer {m['key']}",
                "-H", "Content-Type: application/json",
                "-d", "@temp_payload.json",
                "-o", outfile
            ]
            
            print(f"Running curl for {m['name']}...")
            result = subprocess.run(cmd, timeout=300) # Increased timeout
            duration = time.time() - start
            
            if result.returncode != 0:
                print(f"Error: Curl command failed with code {result.returncode}")
                continue
            
            if not os.path.exists(outfile):
                 print(f"Error: No output file created.")
                 continue
                 
            try:
                with open(outfile) as f:
                    resp = json.load(f)
                    
                if "error" in resp:
                     print(f"API Error: {resp['error']}")
                elif "choices" in resp and len(resp["choices"]) > 0:
                     content = resp["choices"][0]["message"]["content"]
                     print(f"Time: {duration:.2f}s")
                     print(f"Answer: {content.strip() if content else '(Empty Content)'}")
                else:
                     print(f"Unexpected Response: {resp}")
            except json.JSONDecodeError:
                print(f"JSON Decode Error. Content of {outfile}:")
                with open(outfile) as f:
                    print(f.read()[:500])
            
            if os.path.exists(outfile): os.remove(outfile)

        except Exception as e:
             print(f"Exception: {e}")
        print("")
        
        if os.path.exists("temp_payload.json"):
            os.remove("temp_payload.json")


if __name__ == "__main__":
    run_evaluation()
