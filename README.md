# FlyRankAir Airline Assistance

FlyRankAir is a small flight-booking and customer-support app. Passengers can browse flights, book or manage trips, and submit support requests. The support workflow categorizes requests and shows the right contact details.

## AI-powered customer support

When a passenger submits a complaint, FlyRankAir classifies it into a support category such as a flight disruption, refund, baggage issue, or loyalty inquiry. The classifier also returns an urgency level, confidence score, and short explanation. The app uses that result to guide its decision flow, select the relevant FlyRankAir support team, and show the passenger the team's contact information.

For AI classification, the backend can call an OpenAI model through OpenRouter's chat-completions API. The default model is `openai/gpt-4o-mini`; change `LLM_MODEL` in `.env` to select another model supported by your OpenRouter account. The model response is expected in a structured JSON format and validated by the backend. Successful requests also record model latency and token usage in `logs/cost.jsonl`.

The project runs offline by default with `LLM_STUB=1`, using a small deterministic keyword-based classifier instead of making external AI requests. To enable OpenRouter, add your OpenRouter API key as `LLM_API_KEY`, set `LLM_STUB=0` in `.env`, then restart the API:

```powershell
docker compose up --build --force-recreate
```

## What you can do

- Browse seeded flights and book, upgrade, or cancel trips.
- Submit support complaints and view their category, urgency, and referral details.
- Review support ticket counts by category.
- Optionally use Supabase for passenger sign-in and Inngest for local workflow event processing.

## What you need

- Docker Desktop
- Python 3.11 or newer
- The project files

## 1. Extract Inngest

If `inngest.exe` was provided in a ZIP file, extract it into the project folder (the same folder as this README and `docker-compose.yml`). For example, if the archive is named `inngest.zip`, open PowerShell in the project folder and run:

```powershell
Expand-Archive -Path .\inngest.zip -DestinationPath . -Force
```

Confirm that `.\inngest.exe` is now in the project folder.

## 2. Configure Supabase (optional)

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

- **Without Supabase:** leave `SUPABASE_URL` and `SUPABASE_KEY` empty in `.env`. The app opens without a sign-in screen and uses a local demo user.
- **With Supabase:** set `SUPABASE_URL` and `SUPABASE_KEY` in `.env` to your Supabase project URL and public anon/publishable key. The app will show sign-in and account creation. Create an account in the app, then sign in.

Keep Supabase secret/service-role keys private; do not put them in this project or share them.

## 3. Start the API and database

In PowerShell, from the project folder:

```powershell
docker compose up --build
```

Keep this terminal open. The API is at <http://localhost:8000> and its interactive docs are at <http://localhost:8000/docs>.

## 4. Start Inngest (optional)

Open a second PowerShell window in the project folder and run:

```powershell
.\inngest.exe dev -u http://127.0.0.1:8000/api/inngest --no-discovery
```

Ticket triage still works for local testing if you skip Inngest; this starts the local Inngest development server for workflow events.

Inngest runs the event workflow; it is not an LLM. To process events locally without making LLM calls, keep `LLM_STUB=1` in `.env` (the default). Set `LLM_STUB=0` and provide `LLM_API_KEY` only when you want the classifier to call your configured OpenAI model through OpenRouter.

## 5. Install and start the desktop app

Open a third PowerShell window in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m frontend.main
```

If you change Supabase settings after starting Docker, restart the API with `docker compose up --build --force-recreate`.

To stop the API and database, press **Ctrl+C** in the first terminal. To remove the containers while keeping database data, run `docker compose down`.
