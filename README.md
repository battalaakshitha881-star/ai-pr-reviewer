# AI PR REVIEWER
# AI Code Review Bot

An automated code reviewer that comments on pull requests the moment they're opened - no waiting on a human reviewer to get to it.

## The problem

Small teams and solo projects often don't have a dedicated reviewer available right away. PRs sit unreviewed for hours, and by the time feedback comes in, the author has moved on to something else. Basic issues (missed edge cases, unclear logic, style slips) end up shipped or caught much later than they should be.

## What it does

The bot listens for GitHub webhook events on new and updated pull requests. When one comes in, it pulls the diff, sends it to an LLM for review, and posts the feedback directly as a PR comment - covering things like logic issues, readability, and potential bugs.

## How it works

1. GitHub sends a webhook event when a PR is opened or updated.
2. A FastAPI backend receives the event and extracts the diff.
3. The diff is sent to Groq's Llama 3.3 70B (`llama-3.3-70b-versatile`) for review.
4. The model's feedback is posted back to the PR as a comment.

## Tech stack

- **Backend:** FastAPI (Python)
- **LLM:** Groq - Llama 3.3 70B
- **Integration:** GitHub Webhooks
- **Hosting:** Render

## Live demo

https://ai-pr-reviewer-oejv.onrender.com

## Setup

```bash
git clone https://github.com/battalaakshitha881-star/ai-pr-reviewer
cd ai-pr-reviewer
pip install -r requirements.txt
# add your GROQ_API_KEY and GitHub webhook secret to .env
uvicorn main:app --reload
```

Point a GitHub webhook (PR events) at your deployed `/webhook` endpoint to start getting automated reviews.

## Notes

This is my strongest portfolio project - it's a full webhook-to-LLM-to-PR-comment pipeline running in production, not just a notebook demo.
