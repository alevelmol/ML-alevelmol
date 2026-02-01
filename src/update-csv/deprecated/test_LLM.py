import requests

url = "http://localhost:1234/v1/chat/completions"

def test_LLM(prompt):
    payload = {
        "messages":[
            {"role": "user", "content": prompt}
        ]
    }
    response = requests.post(url, json=payload)
    return response.json()["choices"][0]["message"]["content"]

if __name__ == "__main__":
    prompt = input("Enter your prompt: ")
    result = test_LLM(prompt)
    print(result)