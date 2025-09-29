HOW IT WORKS
============

This document explains how to start the project services, how students set themselves up, how developers configure Telegram API access for the project, how teachers use the system, and what to consider when integrating this POC into other systems.

Quick facts
-----------
- Backend: Python + Flask + Flask-SocketIO (ports used by the service manager in development)
  - Webhook Receiver: http://127.0.0.1:5000
  - Teacher Tools API: http://127.0.0.1:5100 (proxied in the frontend under `/api`)
- Frontend: React (Vite dev server), default dev URL: http://localhost:5173
- Demo password for POC accounts: `demo` — verified student emails may login using their email and password `demo`.

1) How to start the services (development)
----------------------------------------
The repo includes a simple service manager `start_all.py` that launches the backend services and the frontend dev server for local development.

Prerequisites
- Python 3.13+ installed
- Node.js (v18+ recommended; this repo used Node v22)
- npm or yarn

Install backend Python dependencies

On Windows (PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

This reads the project's `pyproject.toml` and installs the required packages into the virtual environment.

Install frontend dependencies

```powershell
cd frontend
npm install
```

Start everything with the service manager

From the project root (where `start_all.py` lives):

```powershell
python start_all.py
```

What this does
- Starts the webhook receiver (Flask) on port 5000
- Starts the Teacher Tools API (Flask) on port 5100
- Starts the Vite dev server for the React frontend on port 5173

Notes
- The frontend proxies calls from `/api` to `http://localhost:5100` for convenience during development. If you change backend ports, update `frontend/vite.config.js` or use the `--port` option when running Vite.
- On Windows the service manager uses a shell invocation to launch `npm run dev`. If your shell environment differs, run the frontend manually (see above).

2) Student setup (what students do)
-----------------------------------
This POC supports two ways of creating student accounts:

A. Demo/local students (quick start)
- Students can log in with a demo username (the project contains a small set of demo users) and the password `demo`.
- This is useful for testing and demonstration only.

B. Email-added students (recommended flow for teachers)
- A teacher adds a student by email through the Teacher UI (or API). The system creates a `student_emails` entry and generates a verification token.
- The teacher (or the test/demo runner) will receive the verification token in server logs or via the configured email flow in a production setup.
- The student visits the frontend's Verify Email page with a link containing the token (`/verify?token=...`) or pastes the token into the verification UI.
- Once the token is verified, the student's email is marked verified in the backend. Verified student emails can sign in using their email address and the password `demo`.

3) Developer setup for Telegram API (how to wire up Telegram)
------------------------------------------------------------
This project is a proof-of-concept that integrates with a Telegram bot for messaging. In production you'll need a real Telegram Bot token and a way to receive webhook updates (or use polling).

Steps to configure Telegram for development or production:

1. Create a bot
   - Open Telegram and message @BotFather
   - Use `/newbot` and follow the prompts to create a new bot
   - Copy the provided Bot Token (a string like `123456:ABC-DEF...`)

2. Development vs Production
   - Development: You can run the bot using long polling locally by writing a small polling client that uses `python-telegram-bot` or `telethon` to forward messages to the `webhook_receiver` Flask endpoint, or you can set up a publicly accessible tunnel (ngrok) and use Telegram webhooks.
   - Production: Use a public HTTPS endpoint and set the Telegram webhook to point at your server's `/telegram-webhook` (or equivalent) endpoint.

3. Configure environment variables
   - The backend reads configuration from environment variables or `.env` where supported. Common variables to set:
     - TELEGRAM_BOT_TOKEN: your bot token
     - WEBHOOK_URL: the public URL Telegram should POST updates to (when using webhooks)
     - DATABASE_URL or path to SQLite file (secrets/conversations.db by default in the repo)

4. Set the webhook (if using webhooks)
   - Use Telegram's API to set the webhook:
     ```powershell
     Invoke-RestMethod -Method Get -Uri "https://api.telegram.org/bot<YOUR_TOKEN>/setWebhook?url=<YOUR_HTTPS_URL>/telegram-webhook"
     ```

5. Verify messages arrive
   - Start the webhook receiver or polling client and send messages to your bot from a Telegram account. The backend should receive updates and insert or route messages to the appropriate student/teacher conversation record.

Notes
- For local development, ngrok can expose your local Flask server to Telegram. Start ngrok on the backend port (for example, 5000) and use the ngrok HTTPS URL as WEBHOOK_URL.
- The POC code expects to map Telegram chat IDs to student records (when a student starts the bot the first time, that chat ID is associated with the verified student email in the DB).

Webhook purpose
---------------
The "webhook" endpoint (the repository's `webhook_receiver` service) is the piece that receives incoming updates from Telegram (or other messaging sources) and turns them into actions inside the application.

Why it exists
- Telegram (and similar platforms) will POST update payloads to a URL you control when a user sends a message to your bot. Receiving those POSTs is how the POC learns that a student sent a message and which Telegram chat ID to associate with a student.

What it does (high-level flow)
- Telegram -> POST /telegram-webhook -> `webhook_receiver`
- The webhook receiver parses the incoming update (message text, from/chat id, message id, etc.)
- If the sender's chat ID is already linked to a verified student, the receiver stores the message to the conversation record and/or forwards it to the Teacher Tools service via the internal API or socket
- If the sender is not linked to a student, the webhook can either create a placeholder record, log the event, or return a response instructing the sender how to verify (for the POC it logs the chat ID so a teacher or admin can pair it with a verified email)

Developer notes and best practices
- Local development: use long-polling or an HTTP tunnel (ngrok) to make your local `webhook_receiver` reachable from Telegram. Set the webhook to the tunnel URL.
- Security: validate incoming requests (for example verify TLS, use a shared secret or check sender fields) before trusting payloads.
- Idempotency: Telegram may deliver updates more than once. Make webhook handlers idempotent when possible (use message ids to deduplicate).
- Scalability: in production, front the webhook with a lightweight ingress (nginx/load balancer) and quickly ack Telegram (HTTP 200) while handing off heavier work to background workers or queues.


4) How teachers use the system
------------------------------
The Teacher Tools UI (frontend) provides features for teachers to add students and manage conversations. Typical teacher flow:

1. Login as teacher (demo user available): use the demo teacher account or a configured teacher account.
2. Add a new student by email: in the Teacher UI, use the "Add Student by Email" feature. This writes an entry to `student_emails` and generates a verification token.
3. Deliver the verification token to the student: in production this would be sent by email; in this POC you can copy it from the server logs.
4. Student verifies their email (student visits `/verify?token=...` or uses the verification UI).
5. Once verified, the student can log into the frontend using their email and the password `demo` (or connect via Telegram which will attach the Telegram chat ID to their student record).
6. Teacher can now message the student via the Teacher UI or by interacting through the backend which relays messages to the Telegram bot if the student's chat ID is known.

5) Integration considerations
-----------------------------
If you plan to integrate this POC into a production system or into other services, consider the following:

Authentication & Security
- Replace the "demo" password pattern with a secure authentication system (hashed passwords, password reset flows, proper session/token management, or OAuth).
- Use HTTPS for all public endpoints and secure your webhook endpoints.
- Add rate limiting, input validation, and sanitization on API endpoints.

Persistent Storage
- The POC uses SQLite in `secrets/conversations.db`. For production use a managed database (Postgres, MySQL) and plan for migrations.

Email delivery
- Replace console-based or in-memory token delivery with a real email provider (SendGrid, SES, Mailgun) and add retry/error handling.

Scalability & Reliability
- Move background processing (message relay, heavy tasks) to worker queues (Celery/RQ or serverless functions) if load increases.
- Add health checks, monitoring, and logging aggregation.

Telegram specifics
- Handle Telegram rate limits and message failures gracefully.
- Consider message idempotency, retry logic, and state reconciliation for missed updates.

APIs & Contracts
- Document the Teacher Tools API (`/api` endpoints), add OpenAPI/Swagger, and add unit/integration tests for the backend.

Data Privacy & Compliance
- Store only the necessary PII and be compliant with local regulations (GDPR, COPPA depending on students' ages).
- Provide secure backups and proper data retention/deletion policies.

6) Troubleshooting tips
-----------------------
- If the frontend fails to start from `start_all.py` on Windows, run the frontend manually:
  ```powershell
  cd frontend; npm run dev
  ```
- If the backend cannot bind to the expected ports, check for other services using ports 5000, 5100, or 5173 and stop them or configure alternate ports in `start_all.py` and `frontend/vite.config.js`.
- If verification emails don't arrive in production, check the email provider credentials, inspect logs, and confirm the send API is reachable.

7) Next steps (recommended)
---------------------------
- Add unit tests for the backend `/login` endpoint and for student email verification flows (pytest).
- Add integration tests that exercise the end-to-end flow: teacher adds email -> student verifies -> student logs in -> teacher sends a message.
- Replace demo auth with a proper auth provider (JWT or session-based auth).
- Add an OpenAPI spec and small Postman collection for the Teacher Tools API.

Appendix: Useful commands
-------------------------
Install Python dependencies (from project root):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -e .
```

Install frontend dependencies and run tests:

```powershell
cd frontend; npm install; npm run test; npm run test:coverage
```

Start all services:

```powershell
python start_all.py
```

Contact
-------
If you need help or want me to add backend tests and API docs, tell me and I will add them next.