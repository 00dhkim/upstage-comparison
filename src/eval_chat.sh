#!/bin/bash

# Keys
UPSTAGE_KEY="${UPSTAGE_API_KEY}"
FRIENDLI_KEY="${FRIENDLI_TOKEN}"
OPENAI_KEY="${OPENAI_API_KEY}"

# Helper to capture content
get_response() {
  NAME=$1
  URL=$2
  MODEL=$3
  KEY=$4
  PROMPT=$5
  TOKEN_PARAM_NAME=${6:-max_tokens}
  TEMP_VAL=${7:-0.7}
  
  echo "---------------------------------------------------"
  echo "Evaluating: $NAME"
  echo "Prompt: $PROMPT"
  
  # Use Python to handle Request + Timing to avoid shell date complications
  OUTPUT=$(python3 -c "
import requests, json, time, sys

try:
    start = time.time()
    headers = {'Authorization': 'Bearer $KEY', 'Content-Type': 'application/json'}
    data = {
        'model': '$MODEL',
        'messages': [{'role': 'user', 'content': '''$PROMPT'''}],
        'temperature': $TEMP_VAL,
        '$TOKEN_PARAM_NAME': 500
    }
    
    resp = requests.post('$URL', headers=headers, json=data, timeout=30)
    duration = time.time() - start
    
    if resp.status_code == 200:
        content = resp.json()['choices'][0]['message']['content']
        print(f'Time: {duration:.2f}s')
        print('Response:')
        print(content)
    else:
        print(f'ERROR: {resp.status_code}')
        print(resp.text)
except Exception as e:
    print(f'EXCEPTION: {e}')
")

  echo "$OUTPUT"
  echo ""
}

# 1. Solar Pro 2
# Prompt: Creative Writing (Korean) to test language capability
P_CREATIVE="인공지능이 인간의 친구가 될 수 있는지에 대해 짧은 에세이를 써줘. (3문장 이내)"


get_response "Solar Pro 2" "https://api.upstage.ai/v1/chat/completions" "solar-pro2" "$UPSTAGE_KEY" "$P_CREATIVE"
get_response "Gemma 3" "https://api.friendli.ai/serverless/v1/chat/completions" "google/gemma-3-27b-it" "$FRIENDLI_KEY" "$P_CREATIVE"

# 2. Logic/Reasoning
P_LOGIC="If I have 3 apples and eat one, then buy two more, how many do I have?"
get_response "Solar Pro 2" "https://api.upstage.ai/v1/chat/completions" "solar-pro2" "$UPSTAGE_KEY" "$P_LOGIC"
get_response "Gemma 3" "https://api.friendli.ai/serverless/v1/chat/completions" "google/gemma-3-27b-it" "$FRIENDLI_KEY" "$P_LOGIC"


