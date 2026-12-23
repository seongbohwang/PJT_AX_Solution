# PJT_AX_Solution

## AI consultation widget

The home and Production AX chat widget sends the current question and the selected
language to Django at `/api/chat/`. Django calls SSAFY GMS using a server-side
`GMS_API_KEY`. Set it in the Django environment or in the Git-ignored `.env` file
next to `manage.py`.

```dotenv
GMS_API_KEY=your-ssafy-gms-key
GMS_BASE_URL=https://gms.ssafy.io/gmsapi/api.openai.com/v1
GMS_MODEL=gpt-4o-mini
```

`GMS_BASE_URL` and `GMS_MODEL` are optional. The URL must use the SSAFY GMS HTTPS
gateway. Django reads the file on each request, and process
environment variables take precedence. Keep the key out of frontend files.
The widget never falls back to the production planning key or a demo answer.
Run both servers using the commands below. A missing key returns HTTP 503.
If GMS denies access, check the key and the account's model permissions.
A `gms_tokens_exhausted` response (HTTP 429) indicates that the GMS key needs
more tokens. After replenishing the balance or replacing the key in `.env`,
send the question again.

## Production scheduling assistant

The production scheduling page accepts a natural-language prompt and conversation,
then asks the configured LLM provider to draft a production plan. Include relevant
details such as product, quantity, due date, process sequence, and available equipment.
The assistant asks follow-up questions rather than inventing missing quantities,
deadlines, machine availability, or production rates. Before using production AI, the
user must explicitly consent to sending the prompt and conversation to the provider.
The app does not persist this request data. The endpoint rejects unrelated topics and
obvious personal/contact data, credentials, and prompt override requests before calling
the provider. These checks reduce risk but cannot guarantee that a third-party LLM
provider will not retain or expose submitted data. Do not send customer/personal data,
drawings, trade secrets, credentials, or other sensitive production data to an external
provider; use an approved private or local LLM instead.

For demand forecasting, upload a CSV with product-level monthly quantity history
(at least six observed months). The browser calculates a four-month linear-trend
reference projection from the latest 12 available observations; it does not model
seasonality or external drivers. The original CSV stays in the browser, and only
summarized actuals and projections are included in an LLM request after consent.
Catalog files without monthly product demand data show an unavailable state instead
of fabricated forecasts.

## Run Production AX on Windows

In the project root, set `OPENAI_API_KEY` in the Django process environment or
put a single line `OPENAI_API_KEY=your-key` in `.env.openai.local` next to
`manage.py`. This local file stores the key in plain text and is ignored by Git.
Never put this key in the frontend or share it. The production endpoints use
OpenAI with `gpt-5.4-mini` by default and read the local key on each request.
Explicit `LLM_API_KEY` and `OPENAI_API_KEY` environment variables take precedence.

Start Django in one PowerShell terminal and leave it running.

```powershell
& .\.venv\Scripts\python.exe -B manage.py runserver 127.0.0.1:8000
```

In a second terminal at the project root, start the frontend.

```powershell
npm.cmd --prefix frontend run dev -- --host 127.0.0.1 --strictPort
```

Open http://127.0.0.1:5173/solutions/production-ax. The Vite proxy routes
`/api/` to Django. If `/api/csrf/` fails, check that Django is listening on
port 8000. A 503 with `llm_not_configured` means Django is reachable but the
provider configuration is incomplete.

For another OpenAI-compatible service, set `LLM_PROVIDER` to `openai-compatible` and
provide `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_API_KEY`. A local-compatible endpoint
on `localhost` may omit the key. Production AI endpoints return an explicit
configuration error if `LLM_PROVIDER` is explicitly set to `demo`.
