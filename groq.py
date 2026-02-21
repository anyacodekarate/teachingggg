import config
from openai import OpenAI

GROQ_URL="https://api.groq.com/openai/v1"
MODELS=getattr(config,"GROQ_MODELS",["llama-3.1-8b-instant","mixtral-8x7b-32768"])

def generate_response(prompt:str,temperature:float=0.3,max_tokens:int=512)->str:
    key = getattr(config, "GROQ_API_KEY", None)

    if not key:
      return "Error: GROQ_API_KEY missing in config.py"

client = OpenAI(
    api_key=key,
    base_url=GROQ_URL
)

last_error = None

for model_name in MODELS:
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message.content

    except Exception as e:
        last_error = e
        continue

return (
    "Groq model failed.\n\n"
    f"Tried models: {MODELS}\n\n"
    "Possible fixes:\n"
    "1) Check if GROQ_API_KEY is valid.\n"
    "2) Verify model names inside GROQ_MODELS.\n"
    "3) Ensure internet connection.\n\n"
    f"Error details: {type(last_error).__name__}: {last_error}"
)
