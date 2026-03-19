import os
import random
import time
import requests
from huggingface_hub import InferenceClient

cache = {}

# ========================
# SIMPLE (fallback cuối)
# ========================
def generate_simple(topic, description):
    return f"""
🌿 {topic.upper()} 🌿

{description.capitalize()}.

✨ Một khoảnh khắc bình yên.
#inspiration #{topic.replace(" ", "")}
""".strip()


# ========================
# OPENAI
# ========================
def generate_openai(topic, description):
    from openai import OpenAI

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"Viết bài post ngắn (3-4 dòng, có emoji): {topic} - {description}"

    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=120
    )

    return res.choices[0].message.content


# ========================
# GEMINI (Google)
# ========================
def generate_gemini(topic, description):
    from google import genai

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    prompt = f"Viết bài post ngắn (3-4 dòng, có emoji): {topic} - {description}"

    models = [
        "gemini-2.5-flash",
        "gemini-flash-latest",
        "gemini-2.0-flash"
    ]

    for m in models:
        try:
            print(f"👉 Gemini dùng: {m}")

            res = client.models.generate_content(
                model=m,
                contents=prompt
            )

            return res.text

        except Exception as e:
            print(f"❌ {m} lỗi:", e)

            if "429" in str(e):
                time.sleep(3)

    raise Exception("All Gemini models failed")


# ========================
# HUGGINGFACE - CẬP NHẬT MODEL HOẠT ĐỘNG TỐT HƠN
# ========================
def generate_huggingface(topic, description):
    client = InferenceClient(api_key=os.getenv("HF_API_KEY"),)


    prompt = f"Viết bài post ngắn (3-4 dòng, có emoji): {topic} - {description}"

    completion = client.chat.completions.create(
    model="deepseek-ai/DeepSeek-V3.2:fireworks-ai",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],)

    # Ensure we always return a plain string caption (not a Message object)
    msg = completion.choices[0].message
    try:
        return (msg.get("content") if isinstance(msg, dict) else msg.content).strip()
    except Exception:
        return str(msg).strip()


# ========================
# SINGLE CONTENT (1 bài)
# ========================
def generate_content_once(topic: str, description: str, model: str):
    try:
        if model == "openai":
            print("👉 Using OpenAI")
            return generate_openai(topic, description)

        elif model == "gemini":
            print("👉 Using Gemini")
            return generate_gemini(topic, description)

        elif model == "huggingface":
            print("👉 Using HuggingFace")
            return generate_huggingface(topic, description)

        elif model == "simple":
            print("👉 Using Simple")
            return generate_simple(topic, description)

    except Exception as e:
        print(f"❌ {model} lỗi:", e)

    # 🔥 fallback
    for fallback_model in ["gemini", "huggingface", "simple"]:
        try:
            print(f"🔁 fallback → {fallback_model}")

            if fallback_model == "gemini":
                return generate_gemini(topic, description)

            elif fallback_model == "huggingface":
                return generate_huggingface(topic, description)

            elif fallback_model == "simple":
                return generate_simple(topic, description)

        except Exception as e:
            print(f"❌ {fallback_model} cũng lỗi:", e)

    return "All models failed"


# ========================
# MULTIPLE CONTENT
# ========================
def generate_content(topic: str, description: str, model: str, count: int = 1):
    results = []

    # Ensure variations are not identical within the same request.
    # If we randomly repeat the same "style", the cache can return the same caption.
    variations = [
        "viết sáng tạo",
        "viết cảm xúc",
        "viết truyền cảm hứng",
        "viết ngắn gọn",
        "viết theo bullet points",
        "viết theo dạng kể chuyện",
        "viết mang tính gợi mở câu hỏi",
        "viết theo góc nhìn chuyên gia",
    ]
    random.shuffle(variations)

    for i in range(count):
        print(f"\n🧠 Generating {i+1}/{count}")

        style = variations[i % len(variations)]
        # Add a per-variation instruction token so even deterministic models differ.
        new_description = (
            f"{style}. Biến thể số {i+1}/{count}: "
            f"Hãy tạo caption khác biệt về góc nhìn/CTA/emoji so với các biến thể khác. "
            f"Nội dung: {description}"
        )

        key = f"{topic}:{new_description}:{model}"

        if key in cache:
            print("⚡ CACHE HIT")
            results.append(cache[key])
            continue

        content = generate_content_once(topic, new_description, model)

        cache[key] = content
        results.append(content)

    return results