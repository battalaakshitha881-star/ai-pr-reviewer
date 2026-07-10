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
        try:
            action = payload.get("action")
            pr_title = payload.get("pull_request", {}).get("title", "Unknown")
            diff_url = payload.get("pull_request", {}).get("diff_url")

            print(f"PR Event: {action} - Title: {pr_title}")

            if action in ["opened", "synchronize"]:
                headers = {"Authorization": f"token {GITHUB_TOKEN}"}
                diff_response = requests.get(diff_url, headers=headers)
                diff_text = diff_response.text
        except Exception as outer_error:
            print("---- OUTER ERROR ----")
            print(f"Error: {outer_error}")
            print("---- END ----")
            return {"status": "error", "detail": str(outer_error)}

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

                comments_url = payload["pull_request"]["comments_url"]
                comment_body = {"body": f"🤖 **AI Code Review**\n\n{review_text}"}
                requests.post(comments_url, headers=headers, json=comment_body)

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