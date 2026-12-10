# Edgar Steven Ojeda — IT Portfolio

My personal portfolio and FastAPI application, developed for IS373 at NJIT. The
site presents my work in technical support, Linux systems, networking, and
application development for employers reviewing my projects.

[Portfolio](https://edgarstevenojeda.site)

[GitHub repository](https://github.com/edgaroj52218/my-app-studio)

[Issues and feedback](https://github.com/edgaroj52218/my-app-studio/issues)

## About the project

I am an Information Technology senior at NJIT, expecting to graduate in May 2027.
This portfolio focuses on how I approach technical problems, with project
explanations organized around the problem, approach, and result. The interface
uses a navy and teal palette, an original ESO initials mark, and responsive
layouts for desktop and mobile screens.

The application includes:

- **Personal portfolio:** background, selected projects, and a résumé section.
  - **IT490 Systems Integration:** a project page describing my contributions to UFW firewall configuration and PHP session authentication in a four-VM team application using RabbitMQ.
- **Linux Networking Assistant:** a chat for Ubuntu networking questions and follow-ups, with links to the Ubuntu Server and sudo-rs passages behind each reply.
- **Member accounts:** signup, login, a private dashboard, and logout.
- **Admin permissions:** protected browser and API routes that check the user's current role on the server. New accounts are members; admin access is assigned through a trusted terminal command.

The Linux Networking Assistant remains a work in progress. The portfolio labels
its deployment case study as in progress as well.

## Technology

- Python 3.12+, FastAPI, and Uvicorn
- Jinja2 templates, CSS, and JavaScript
- SQLite for account/session data and the assistant's source index
- Password hashing, signed expiring JWTs in HttpOnly cookies, CSRF protection,
  and server-side session revocation
- Optional OpenAI embeddings and answer generation for the Linux assistant
- Black, Pylint, pytest, and Playwright/Chromium for automated checks
- GitHub Actions for Linux and Windows checks, with Docker deployment support

## Run locally

Use Python 3.12 or later. For a fresh copy of this repository:

```sh
git clone git@github.com:edgaroj52218/my-app-studio.git
cd my-app-studio
python studio.py setup
python studio.py run
```

If you already have this folder and its environment prepared, run
`python studio.py run` from the existing clone. On systems where Python is
invoked as `python3`, use that command instead of `python`.

Setup creates a local `.venv`, installs the pinned dependencies, and installs
Chromium for browser checks. No Node setup or local Docker installation is
needed to run the app.

Open the address printed in the terminal, normally [http://127.0.0.1:8000](http://127.0.0.1:8000). 
Leave the terminal running and use **Ctrl + c** to stop the app.

Saved Python changes restart the development app. Saved template, CSS, and JavaScript changes refresh the browser automatically. For a preview without automatic reload, use `python studio.py run --plain`; refresh after template or CSS edits, and restart the app after Python edits. If the default port is busy, use `python studio.py run --port 8001` and open its printed address.

## Explore the application

| Route | Purpose |
|---|---|
| `/` | Public portfolio, selected projects, and résumé section |
| `/projects/it490` | IT490 team project and my contribution |
| `/rag` | Linux Networking Assistant |
| `/rag/import` | Imported source passages, citations, and embedding status |
| `/signup` and `/login` | Member registration and sign-in |
| `/dashboard` | Private member dashboard |
| `/admin` and `/api/admin` | Admin-only page and API |
| `/docs` | Application API map |
| `/health` | Application health response |

Use throwaway accounts for local testing. To promote an existing local test account, run this in another terminal in the same clone:

```sh
python studio.py user role YOUR-TEST-USERNAME --role admin
```

Use `--role member` to change it back. The server checks the current role on the next protected request, including for an existing session.

## Linux Networking Assistant

The assistant imports the bundled documentation into a separate SQLite index at startup. Without an API key, it provides a labeled keyword-search preview and does not generate an answer.

Open `/rag` to start a conversation. Each reply keeps its own sources. Follow-ups can use the last three exchanges on the page. New chat or a reload clears the conversation. The application does not store chat transcripts in its database.

To enable vector retrieval and generated answers locally, add `OPENAI_API_KEY` to the ignored `.env` file beside `studio.py`, then restart the app. The current implementation uses `text-embedding-3-small` for embeddings and `gpt-4o-mini` for answers. Document vectors are created on demand and reused. The app limits model-enabled requests to 12 per UTC day across all visitors to that instance, then falls back to keyword search.

The answer view displays up to three passages with cosine similarity scores of at least 0.30 and links to the original source lines. If none meets that threshold, the app skips answer generation. The model can also abstain if the retrieved passages contain insufficient evidence.

## Checks

Run the full local check:

```sh
python studio.py check
```

This runs Black, Pylint, pytest, cumulative lesson contracts through the stage recorded in `studio.json`, and real Chromium browser journeys. The current marker is APP-003, covering the homepage, accounts, and role permissions.

`python studio.py check --fast` omits browser journeys and is only a partial check. GitHub Actions also runs the full command on Linux and Windows.

For a separate live-model check, start the app with its API key configured and run:

```sh
python scripts/check_review2.py http://127.0.0.1:8000
```

This sends one real question to the running assistant and checks its retrieval, citation, and generated answer. It uses the configured API account and counts against the app's daily model-request limit; the normal automated checks use mocked provider responses instead.

## Repository guide

| Path | Contents |
|---|---|
| `app/` | Application routes, branding, security, database, and retrieval logic |
| `app/templates/` and `app/static/` | Page templates, styles, scripts, and portfolio assets |
| `app/data/` | Bundled source passages and license records for the assistant |
| `tests/` and `contracts/` | Automated tests and cumulative lesson requirements |
| `studio.py` and `studio_tools/` | Setup, development server, checks, and progress tools |
| `scripts/check_review2.py` | Live Linux assistant evaluation |
| `deploy/` and `Dockerfile` | Container deployment configuration and instructions |

## Project records and deployment

[SPEC.md](SPEC.md) records the original lesson decisions and evidence links.

[LEARNING.md](LEARNING.md) contains reviewed, AI-drafted summaries of learner contributions and assistance. These are development records; the application source and current checks establish the implemented behavior.

This repository owns the FastAPI application. Hosting, proxy, and domain management are handled separately. See the [deployment guide](deploy/README.md) for the existing Docker/Traefik setup and the Practical Test site at [proof.edgarstevenojeda.site](https://proof.edgarstevenojeda.site). GitHub Pages cannot run this Python application.

Keep API keys, signing secrets, local SQLite databases, and virtual environments out of Git. The project's ignore rules cover the standard local runtime files.
See the [security notes](docs/security.md) for the account and session design.

## Credits

Adapted from [IS373 App Studio](https://github.com/kaw393939/is373-app-studio)
for my NJIT coursework, with AI assistance during development and documentation.
The original lesson guides remain available in [docs/lessons](docs/lessons).
