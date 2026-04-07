# Symplichain Hackathon Reference Document

Welcome to the Symplichain Hackathon! This document is designed to help you break down the complex system design and engineering challenges into manageable, easy-to-understand steps. Remember, the evaluators are looking for **how you think** and **how you justify your choices**, not just perfect answers.

## 1. Objective

**Goal:** To design scalable system architectures, establish automated deployment pipelines (CI/CD), and demonstrate logical debugging methodologies for the Symplichain logistics platform.
**Purpose:** To showcase your problem-solving skills, understanding of modern web architectures (Django, React, AWS), and ability to make practical, cost-effective technical decisions.

## 2. Technical Requirements

To complete this assignment, you don't need to write a fully functioning application, but you need to understand the following tools conceptually:

- **Backend & Task Queue:** Python, Django/Django Rest Framework (DRF), Celery, Redis (ElastiCache).
- **Database:** PostgreSQL (AWS RDS).
- **Frontend & Mobile:** React, Tailwind CSS (and conceptual knowledge of mobile frameworks like React Native, Swift, or Kotlin).
- **Infrastructure (AWS):** EC2 (Servers), S3 (File Storage), CloudFront (CDN), CloudWatch (Monitoring).
- **DevOps:** GitHub Actions (for CI/CD), Nginx, Gunicorn.
- **Documentation Tools:** Word/Google Docs (for the final PDF), Draw.io / PowerPoint / Pen & Paper (for architecture diagrams).

## 3. Step-by-Step Instructions

Here is how you should approach each part of the hackathon sequentially.

### Part 1: Shared Gateway Problem (Rate Limiting)

**The Problem:** You have 25 customers making >20 requests/second, but the external API only allows exactly 3 requests/second.

- **Step 1.1: Understand the Goal.** You need a "waiting room" (queue) for requests so they don't get dropped, and a "bouncer" (rate limiter) that only lets 3 requests pass every second.
- **Step 1.2: Design the Architecture.** Since the stack uses Celery and Redis, use them! Redis can store the queues, and Celery workers can process them.
- **Step 1.3: Enforce the Rate Limit.** Research how to use a "Token Bucket" algorithm or Celery's built-in `rate_limit` feature to ensure workers never exceed 3 tasks/sec.
- **Step 1.4: Design for Fairness.** *Crucial step.* If Customer A sends 100 requests, Customer B shouldn't wait. Instead of one giant queue, conceptualize **Customer-Specific Queues** or a "Round-Robin" dispatcher that takes one request from A, one from B, etc.
- **Step 1.5: Handle Failures.** If the API fails, you shouldn't retry immediately and spam it. Research and explain **"Exponential Backoff"** (wait 1s, then 2s, then 4s, etc., before retrying).

### Part 2: Mobile Architecture

**The Problem:** Design a mobile app version of SymFlow that is highly optimized and low-friction.

- **Step 2.1: Choose the Tech Stack.** * *Option A (React Native):* Great because the web team already uses React. You can share logic.
    - *Option B (Native Kotlin/Swift):* Better performance, but requires two separate codebases.
    - *Action:* Pick one and justify *why* it's the best for a fast-moving startup.
- **Step 2.2: Define the Interaction Model.** How will truck drivers use this? Clicking tiny buttons is hard while working. Suggesting voice commands (leveraging SymAI) or large swipe gestures reduces friction.

### Part 3: CI/CD and Deployment Pipeline

**The Problem:** Automate deployments to Staging and Production using GitHub Actions.

- **Step 3.1: Define the Triggers.** Your YAML file needs to know *when* to run. Set it to trigger on a `push` to the `staging` branch or `main` branch.
- **Step 3.2: Outline the Steps (Jobs).** For a Django/React app on EC2:
    1. Check out the code.
    2. Log into AWS (using Secrets).
    3. Build the Frontend (React).
    4. Copy Frontend files to S3.
    5. SSH into the EC2 instance, pull the new code, run database migrations, and restart `gunicorn` and `celery`.
- **Step 3.3: Think about Docker/Terraform (Bonus).** If you know Docker, mention how containerizing the app makes it so you don't have to manually install dependencies on EC2.

### Part 4: Debugging the Monday Outage

**The Problem:** Photo uploads are failing. The path is: App -> EC2 (Django) -> S3 -> Celery -> Bedrock -> RDS.

- **Step 4.1: Start at the Source.** Don't guess; follow the path of data.
    1. *Check Django Logs on EC2 first:* Did the request even reach the server? Did it successfully save to S3? (Use `tail -f` or CloudWatch).
- **Step 4.2: Move to the Queue.** If Django says "saved to S3 successfully", check Celery.
2. *Check Celery Flower Dashboard:* Are tasks queued up? Are they failing?
- **Step 4.3: Check External Services.** If Celery is failing mid-task:
3. *Check AWS CloudWatch:* Is Bedrock throwing timeout errors?
4. *Check RDS:* Are there database connection limits preventing the final result from being saved?
- **Step 4.4: Document your flow.** Write down exactly what you would type or look at in each system.

## 4. Project Structure

When you are ready to submit, your files should be organized cleanly.

**Option A: Everything in a PDF (Recommended if simple)**

- `Firstname_Lastname_Symplichain.pdf`
    - Page 1: Part 1 - Shared Gateway Architecture & Explanation
    - Page 2: Part 2 - Mobile Architecture Stack & Interaction Model
    - Page 3: Part 3 - CI/CD Explanation + GitHub Actions YAML text pasted in
    - Page 4: Part 4 - Step-by-Step Debugging flow

**Option B: PDF + GitHub Repository (If you want to showcase repo structure)**

- **PDF Document:** Contains answers for Parts 1, 2, and 4.
- **GitHub Repository Link:** (Include link in your email and PDF)
    - `README.md` (Brief intro to the repo)
    - `.github/workflows/`
        - `staging-deploy.yml` (Code for Part 3)
        - `production-deploy.yml` (Code for Part 3)

## 5. Example Codes (Conceptual Snippets)

*Note: These are illustrative snippets to guide your thinking, not complete solutions to copy-paste.*

### Snippet A: Conceptualizing "Fairness" in Python (Part 1)

Instead of processing a single list, imagine processing a dictionary of user queues:

```
# Conceptual logic, not production code
user_queues = {
    "Customer_A": [req1, req2, req3... req100],
    "Customer_B": [req1],
    "Customer_C": [req1, req2]
}

def process_fairly():
    # Pick one from A, one from B, one from C...
    # ensuring no one customer hogs the 3 req/sec limit.
    for customer in active_customers:
        request = pop_request(customer)
        send_to_external_api(request)
```

### Snippet B: GitHub Actions Trigger (Part 3)

This shows how you tell GitHub *when* to run your deployment script.

```
name: Deploy to Staging

# This triggers the workflow when code is pushed to the 'staging' branch
on:
  push:
    branches:
      - staging

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v3

      # ... subsequent steps would involve AWS login, S3 sync, and SSH to EC2
```

### Snippet C: Debugging Commands (Part 4)

If you SSH into the EC2 instance, here is how you might check the Django logs:

```
# View the last 100 lines of the gunicorn/django log to see incoming requests
tail -n 100 /var/log/gunicorn/error.log

# Search specifically for "S3 upload failed" in the logs
grep "S3" /var/log/nginx/error.log
```

## Practical tools you can use to prepare the submission

For the PDF:

- Google Docs
- Word
- PowerPoint
- Canva
- Notion export
- Any PDF exporter

For diagrams:

- Draw.io
- Excalidraw
- PowerPoint shapes
- Hand-drawn photo also allowed

For code files:

- VS Code
- GitHub repo for the GitHub Actions YAML
