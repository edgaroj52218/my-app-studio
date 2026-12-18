# Edgar Steven Ojeda — IT Portfolio

My personal portfolio and FastAPI application, developed for IS373 at NJIT. The
site presents my work in technical support, Linux systems, networking, and
application development for employers reviewing my projects.

[Portfolio](https://edgarstevenojeda.site)

[GitHub repository](https://github.com/edgaroj52218/my-app-studio)

[Issues and feedback](https://github.com/edgaroj52218/my-app-studio/issues)

Open `/projects/case-studies` on the running app to explore the portfolio,
Linux Networking Assistant and IT490 Systems Integration case studies.
See the [dated audit and evaluation table](docs/individual-final.md) for observed
results and checks still needed. The routes below describe this checkout.

## About the project

I am an Information Technology senior at NJIT, expecting to graduate in May 2027.
This portfolio focuses on how I approach technical problems, with project
explanations organized around the problem, approach, and result. The interface
uses a navy and teal palette, an original ESO initials mark, and responsive
layouts for desktop and mobile screens.

The application includes:

- **Personal portfolio:** background, selected projects, and a résumé section.
  - **IT490 Systems Integration:** a project page describing my contributions to UFW firewall configuration and PHP session authentication in a four-VM team application using RabbitMQ.
- **Linux Networking Assistant** lets visitors chat with Ping about Ubuntu networking. Technical replies link to the selected Ubuntu OS and sudo-rs passages.
- **Member accounts:** signup, login, a private dashboard, and logout.
- **Admin permissions:** protected browser and API routes that check the user's current role on the server. New accounts are members; admin access is assigned through a trusted terminal command.

Career Pathway Explorer documents my contribution to the group’s search interface,
content review and matching rule. The separate deployment case study is in progress.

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
| `/projects/case-studies` | Portfolio, Linux assistant and IT490 case studies |
| `/projects/portfolio` | Career research, employer evidence and portfolio decisions |
| `/projects/linux-networking-assistant` | Technical case study, gateway walkthrough and peer checks |
| `/projects/career-pathway-explorer` | Group case study and individual contributions |
| `/projects/it490` | IT490 team project and my contribution |
| `/rag` | Ping, the Linux Networking Assistant |
| `/rag/import` | Imported source passages, citations, and embedding status |
| `POST /rag/chat` | JSON question and optional history, returning one HTML exchange |
| `POST /api/rag/ask` | JSON question and optional history, returning the retrieval trace |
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

Startup reads five pinned JSON source records under `app/data/`. It imports
15 task-based passages into `linux-networking.sqlite3` alongside the account
database. An unchanged snapshot preserves vectors. Changed sources or a new
embedding model rebuild both the passages and full-text index, clearing cached
vectors while preserving usage counts. Restart the app after changing source data.
The public import page is read-only. There is no public upload or reindex action.

The December 17, 2026 refresh follows Canonical's move from Ubuntu Server
to Ubuntu OS documentation. Each JSON record stores its source commit, file
blob ID, capture date, license and the line numbers used for each passage.
The app uses these local snapshots and makes no documentation requests at startup.

| Source | Questions covered |
|---|---|
| [Network configuration](app/data/ubuntu-networking.json) | Interfaces, address details, default routes, link speed, Netplan state and hostname lookup order |
| [DNS](app/data/ubuntu-dns.json) | Which server is upstream of the resolver stub? How can I compare BIND9 cache timings? |
| [OpenSSH](app/data/ubuntu-ssh.json) | Which configuration wins? Where can I see key login errors? |
| [UFW](app/data/ubuntu-firewall.json) | How do I check rules, preview a change or inspect a profile? |
| [sudo-rs](app/data/sudo-shell.json) | How do I check permitted commands or open an authorized login shell? |

To refresh again, read the upstream guides at a specific commit, verify the
license, preserve IDs for unchanged tasks and update the excerpts, metadata
and line ranges together. Check the pinned links, update the gateway citation
check if its lines move and rerun the retrieval tests. Earlier JSON traces
record the versions actually tested.

Open `/rag` and tell Ping what happened. The optional “Need a starting point?”
menu has six prompts. [Conversation cues](app/features/conversation.py) handle
short greetings, thanks and a few vague symptoms locally, even with no key.
These scripted replies use mode `Conversation`, have no model or sources
and consume no model slots. Technical questions still go through retrieval.

The chat sends up to three recent technical exchanges. It skips canned replies
so a quick “thanks” doesn’t displace the last topic. Some follow-ups include
the previous question and an excerpt of the reply in the search query. Try
“How do I check my gateway?” then “What should I look for?” Each technical
reply keeps its own sources. New chat clears the page. Without JavaScript
the form posts one message to `/rag` and reloads the page without history.
The app stores no chat transcripts in SQLite. Keep private details out of chat.

Ping accepts one message at a time. While a reply is pending, **Stop waiting**
restores the draft. The browser does the same after 75 seconds. Stopping the
wait does not guarantee cancellation of a request already running on the
server. Resending can use another model slot. If an older tab has a frozen
Send button, copy any draft first and hard-refresh the page with Ctrl+F5 on
Windows. The chat script now revalidates when the page loads.

To enable vector retrieval and generated answers locally, add `OPENAI_API_KEY` to the ignored `.env` file beside `studio.py`, then restart the app. The current implementation uses `text-embedding-3-small` for embeddings and `gpt-4o-mini` for answers. Document vectors are created on demand and reused. The app limits model-enabled requests to 12 per UTC day across all visitors to that instance, then falls back to keyword search.

The answer view displays up to three passages with cosine similarity scores of at least 0.30 and links to the original source lines. If none meets that threshold, the app skips answer generation. The model can also abstain if the retrieved passages contain insufficient evidence.

For a list of two or three independent actions that Ping recognizes, it embeds
the actions together in one API call and takes the best qualifying hit per
action. Repeated hits share a source card showing the matched actions and
the highest of their scores. Those scores refer to individual actions.
Ordinary questions and context-dependent follow-ups keep a single search.
The split uses English verb and punctuation patterns and can miss other wording.
Both paths use one daily slot per message.

For explicit UFW questions, both vector and keyword search distinguish active
rules, proposed changes and application profiles. A request to show current
rules excludes the preview and profile passages. The usual similarity cutoff
still applies. A dry run cannot tell you which rules are currently in force.

Before displaying generated text, Ping checks the bracketed source IDs against
the retrieved set. For separate actions, each selected passage must be cited.
Ping checks terminal lines, selected output labels and common command patterns
in inline code and prose against the cited text. It also rejects common claims
that equate a next hop with a final destination. These checks depend on wording.
If an unverified draft comes back in under eight seconds,
Ping makes at most one additional generation call with the same evidence.
That can add provider cost within the same daily slot. A second failure or
a slow unverified draft leaves the guides available without an answer. These
checks cannot establish the truth of every sentence. For recognized questions
about current settings, the app supplies a missing machine-access disclaimer
and withholds replies containing a detected non-loopback example IP.

A question consumes a slot before vector retrieval, even if it fails or finds
no evidence. Without a key or after the limit, SQLite FTS5 returns at most one
keyword match without a generated answer. The assistant cannot inspect your VM.
Treat addresses in the documentation as examples. The [December 17 hosted
checks](docs/review/linux-routing-2026-12-17.json) exposed a missed paraphrase
and a generated answer that confused a sample address with a live setting.
The updated prompt and interface clarify that distinction. A separate note
in NET-gateway explains default-route selection and the roles of `via` and
`src`. Its references appear alongside the original Ubuntu example. Keyword
and vector search use the same expanded passage.

In the [five-passage live retest](docs/review/linux-routing-local-2026-12-17.json),
NET-gateway ranked first for both questions. The second answer suggested
checking the VM directly and avoided claiming the sample address was current.
It omitted an inline citation. The Sources panel links to the retrieved passages.
The [15-passage live check](docs/review/linux-expanded-local-2026-12-17.json)
ranked the expected passage first for both routing questions and the three
new chat starters. All five answers cited the expected passage in that run.

The chat labels example values in replies, including code blocks and source
excerpts. Compare highlighted output with your VM's own output. When a command
contains an example argument, check the value before running it. The
[display helper](app/network_examples.py) recognizes IP and MAC addresses,
common Linux interface names and port numbers in supported contexts. It can
miss unusual formats. Unmarked output is still illustrative. Highlighting
leaves the JSON answer, stored passages and search index unchanged.

## Checks

Run the full local check:

```sh
python studio.py check
```

This runs Black, Pylint, pytest, cumulative lesson contracts through the stage recorded in `studio.json`, and real Chromium browser journeys. The current marker is APP-003, covering the homepage, accounts, and role permissions.

`python studio.py check --fast` omits browser journeys and is only a partial check. GitHub Actions also runs the full command on Linux and Windows.

For a no-cost preview, leave the key unset in both the environment and `.env`.
Try the gateway question, open NET-gateway and compare the stored passage with
the pinned lines. The normal suite uses temporary databases, mocked providers
and keyless Chromium journeys. On Windows the suite needs permission to create
a symbolic link in a temporary test folder.

### Recheck both routing questions locally

From the repository root in Windows PowerShell, run the free keyword check.
It ignores any API key and uses a temporary database.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_routing
```

For the paid check, set `OPENAI_API_KEY` in the ignored `.env` beside
`studio.py`. Run this command only when the API charges are approved.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_routing --live
```

Both commands use the local FastAPI test client. No running server is needed.
The live check embeds all 15 passages and submits each selected question once.
It uses neither the hosted quota nor the regular local database. Look for
`Vector search`, NET-gateway ranked first and its ID in `verified_in_import`.
Read both answers. The first should explain when a default route applies.
The second should distinguish the example gateway from the source address
and say the actual VM gateway requires that machine's own route output.

Append `--technical` to either command to include DNS, SSH configuration and
UFW preview. This brings the total to five questions. Use the following
command for the free keyword check of those five prompts.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_routing --technical
```

For the eight-question local evaluation, the following command uses live
OpenAI calls and may incur charges. It adds the gateway walkthrough, a
three-action request and an unsupported sports question. Check the returned
answers against the cited text as well as inspecting the pass flags.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_routing --technical --demo --live
```

Append `--variations` to include four additional prompts covering UFW wording,
a contracted gateway question, a partially supported question and the meaning
of `via` and `src`. The combined check uses all 12 slots in a temporary local
database. Review the wording and the cited evidence in the generated report.

### Check one question against a running app

With approval for a separate paid request, start the app with its key and run:

```sh
python scripts/check_review2.py http://127.0.0.1:8000
```

This sends one real question and checks the top hit, citation URL and basic
answer content. It can trigger multiple provider calls. Inspect the response
and open the source to verify the claims yourself.

## Repository guide

| Path | Contents |
|---|---|
| `app/` | Application routes, branding, security, database, and retrieval logic |
| `app/templates/` and `app/static/` | Page templates, styles, scripts, and portfolio assets |
| `app/data/` | Bundled source passages and license records for the assistant |
| `tests/` and `contracts/` | Automated tests and cumulative lesson requirements |
| `studio.py` and `studio_tools/` | Setup, development server, checks, and progress tools |
| `scripts/check_review2.py` | Live Linux assistant evaluation |
| `scripts/check_routing.py` | Routing and optional troubleshooting questions in offline or live mode |
| `deploy/` and `Dockerfile` | Container deployment configuration and instructions |

## Project records and deployment

[SPEC.md](SPEC.md) records the original lesson decisions and evidence links.
The later [individual project record](https://github.com/edgaroj52218/is373-individual-projects)
separates Review 4 outcomes from earlier planning and Build evidence.

The [workflow](.github/workflows/check.yml) checks pull requests on Linux and
Windows. When deployment is enabled, a push or manual run on `main` can release
the tested image automatically. Review release approval before merging.

[LEARNING.md](LEARNING.md) contains reviewed, AI-drafted summaries of learner contributions and assistance. These are development records; the application source and current checks establish the implemented behavior.

This repository owns the FastAPI application. Hosting, proxy, and domain management are handled separately. See the [deployment guide](deploy/README.md) for the existing Docker/Traefik setup and the Practical Test site at [proof.edgarstevenojeda.site](https://proof.edgarstevenojeda.site). GitHub Pages cannot run this Python application.

Keep API keys, signing secrets, local SQLite databases, and virtual environments out of Git. The project's ignore rules cover the standard local runtime files.
See the [security notes](docs/security.md) for the account and session design.

## Credits

Adapted from [IS373 App Studio](https://github.com/kaw393939/is373-app-studio)
for my NJIT coursework, with AI assistance during development and documentation.
The original lesson guides remain available in [docs/lessons](docs/lessons).
