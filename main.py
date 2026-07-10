import os
import requests
from groq import Groq
from fastapi import FastAPI, Request
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

app = FastAPI()

@app.post("/webhook")
async def github_webhook(request: Request):
    event_type = request.headers.get("X-GitHub-Event")
    payload = await request.json()

    if event_type == "pull_request":
        action = payload.get("action")
        pr_title = payload["pull_request"]["title"]
        diff_url = payload["pull_request"]["diff_url"]

        print(f"PR Event: {action} — Title: {pr_title}")

        if action in ["opened", "synchronize"]:
            headers = {"Authorization": f"token {GITHUB_TOKEN}"}
            diff_response = requests.get(diff_url, headers=headers)
            diff_text = diff_response.text

            prompt = f"""You are a senior code reviewer. Review this code diff and give constructive, specific feedback in 3-5 bullet points. Focus on bugs, code quality, and best practices.

Diff:
{diff_text}
"""
            try:
                chat_completion = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model="llama-3.3-70b-versatile",
                )
                review_text = chat_completion.choices[0].message.content
                print("---- AI REVIEW ----")
                print(review_text)
                print("---- END REVIEW ----")
            except Exception as e:
                print("---- AI REVIEW FAILED ----")
                print(f"Error: {e}")
                print("---- END ----")
    else:
        print(f"Received event: {event_type} (ignoring for now)")

    return {"status": "received"}