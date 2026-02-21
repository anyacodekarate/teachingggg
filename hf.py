import config
from huggingface_hub import InferenceClient

MODELS = getattr(
    config,
    "HF_MODELS",
    ["mistralai/Mistral-7B-Instruct-v0.2"]
)


def generate_response(prompt: str, temperature: float = 0.3, max_tokens: int = 512) -> str:
    key = getattr(config, "HF_API_KEY", None)

    if not key:
        return "Error: HF_API_KEY missing in config.py"

    last_error = None

    for model_name in MODELS:
        try:
            client = InferenceClient(model=model_name, token=key)

            response = client.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content

        except Exception as e:
            last_error = e
            continue

    return (
        "Hugging Face model failed.\n\n"
        f"Tried models: {MODELS}\n\n"
        "Possible fixes:\n"
        "1) Check if HF_API_KEY is valid.\n"
        "2) Accept model license on HuggingFace website.\n"
        "3) Try a different model in HF_MODELS.\n\n"
        f"Error details: {type(last_error).__name__}: {last_error}"
    )
