import json
import os
import time
import subprocess


UPSTAGE_API_KEY = os.environ.get("UPSTAGE_API_KEY")
FRIENDLI_TOKEN = os.environ.get("FRIENDLI_TOKEN")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

CLOVA_API_KEY = os.environ.get("CLOVA_API_KEY")
CLOVA_CHAT_URL = os.environ.get("CLOVA_CHAT_URL")
CLOVA_MODEL = os.environ.get("CLOVA_MODEL")

KAKAO_API_KEY = os.environ.get("KAKAO_API_KEY")
KAKAO_CHAT_URL = os.environ.get("KAKAO_CHAT_URL")
KAKAO_MODEL = os.environ.get("KAKAO_MODEL")

SKT_API_KEY = os.environ.get("SKT_API_KEY")
SKT_CHAT_URL = os.environ.get("SKT_CHAT_URL")
SKT_MODEL = os.environ.get("SKT_MODEL")


NEEDLE = """
<table id='2' style='font-size:14px'>
<thead><tr><td>계정 코드</td><td>세분</td><td>계정과목</td><td>계정 코드</td><td>세분</td><td>계정과목</td><td>계정 코드</td><td>세분</td><td>계정과목</td><td>계정 코드</td><td>세분</td><td>계정과목</td></tr></thead>
<tbody>
<tr><td colspan="3">유동자산</td><td colspan="3">유동부채</td><td colspan="3">비용</td><td rowspan="32">61047 　 　 　</td><td rowspan="2">　 01</td><td>조사활동비(403,723)</td></tr>
<tr><td>11118</td><td>00</td><td>소액현금</td><td>41018</td><td>00</td><td>미지급금</td><td>60127</td><td>00</td><td>성과급(101)</td><td>도급경비</td></tr>
<tr><td>11127</td><td>00</td><td>당좌예금</td><td>41072</td><td>01</td><td>미지급비용(차입금이자)</td><td>　</td><td></td><td>성과급/능률제고수당</td><td>02</td><td>국내여비</td></tr>
</tbody></table>
"""

NOISE = """
[요리 레시피: 김치찌개]
김치찌개를 맛있게 끓이려면 잘 익은 김치가 필수입니다. 돼지고기를 넣고 볶다가 김치를 넣고 함께 볶아줍니다.
물이나 육수를 붓고 끓이다가 두부, 대파, 청양고추를 넣으면 완성됩니다. 간은 새우젓이나 국간장으로 맞추세요.
""" * 40

CONTEXT = f"{NOISE}\n{NEEDLE}\n{NOISE}"
QUERY = "국내여비의 계정과목은? (계정 코드와 함께 답해주세요)"


MODELS = [
    {
        "name": "Solar Pro 2",
        "url": os.environ.get("UPSTAGE_CHAT_URL", "https://api.upstage.ai/v1/chat/completions"),
        "model": os.environ.get("UPSTAGE_MODEL", "solar-pro2"),
        "key": UPSTAGE_API_KEY,
        "params": {"temperature": 0.0},
    },
    {
        "name": "HyperCLOVA X",
        "url": CLOVA_CHAT_URL,
        "model": CLOVA_MODEL,
        "key": CLOVA_API_KEY,
        "params": {"temperature": 0.0},
    },
    {
        "name": "K-EXAONE",
        "url": os.environ.get("FRIENDLI_CHAT_URL", "https://api.friendli.ai/serverless/v1/chat/completions"),
        "model": os.environ.get("FRIENDLI_EXAONE_MODEL", "LGAI-EXAONE/K-EXAONE-236B-A23B"),
        "key": FRIENDLI_TOKEN,
        "params": {"temperature": 0.0},
    },
    {
        "name": "KoGPT",
        "url": KAKAO_CHAT_URL,
        "model": KAKAO_MODEL,
        "key": KAKAO_API_KEY,
        "params": {"temperature": 0.0},
    },
    {
        "name": "A.X",
        "url": SKT_CHAT_URL,
        "model": SKT_MODEL,
        "key": SKT_API_KEY,
        "params": {"temperature": 0.0},
    },
]


def run_evaluation() -> None:
    print(f"Context Length: {len(CONTEXT)} chars")
    print(f"Query: {QUERY}\n")

    for model in MODELS:
        name = model["name"]
        url = model["url"]
        key = model["key"]

        if not url or not key or not model["model"]:
            print(f"--- {name} ---")
            print("Skipped: missing API URL/model/key in environment.")
            print("")
            continue

        payload = {
            "model": model["model"],
            "messages": [
                {"role": "system", "content": "You are a helpful assistant. Answer based on the context provided."},
                {"role": "user", "content": f"Context:\n{CONTEXT}\n\nQuestion: {QUERY}"},
            ],
            **model["params"],
        }

        print(f"--- {name} ---")
        try:
            with open("temp_payload.json", "w") as handle:
                json.dump(payload, handle)

            outfile = f"response_{name.replace(' ', '_')}.json"
            if os.path.exists(outfile):
                os.remove(outfile)

            cmd = [
                "curl",
                "-s",
                url,
                "-H",
                f"Authorization: Bearer {key}",
                "-H",
                "Content-Type: application/json",
                "-d",
                "@temp_payload.json",
                "-o",
                outfile,
            ]

            start = time.time()
            result = subprocess.run(cmd, timeout=300, check=False)
            duration = time.time() - start

            if result.returncode != 0:
                print(f"Error: Curl failed with code {result.returncode}")
                print("")
                continue

            if not os.path.exists(outfile):
                print("Error: No output file created.")
                print("")
                continue

            with open(outfile) as handle:
                response = json.load(handle)

            if "error" in response:
                print(f"API Error: {response['error']}")
            elif "choices" in response and response["choices"]:
                content = response["choices"][0]["message"]["content"]
                print(f"Time: {duration:.2f}s")
                print(f"Answer: {content.strip() if content else '(Empty Content)'}")
            else:
                print(f"Unexpected Response: {response}")
            print("")
        except json.JSONDecodeError:
            print("JSON Decode Error: Response not valid JSON.")
            print("")
        except Exception as exc:
            print(f"Exception: {exc}")
            print("")
        finally:
            if os.path.exists("temp_payload.json"):
                os.remove("temp_payload.json")
            if os.path.exists(outfile):
                os.remove(outfile)


if __name__ == "__main__":
    run_evaluation()
