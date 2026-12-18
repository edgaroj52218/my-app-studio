# IS373 Individual Final · evidence audit

## December 18, 2026 · Final wording checks

The [PR #15 checks](https://github.com/edgaroj52218/my-app-studio/pull/15/checks) track the latest revision. The portfolio, assistant and audit share this PR. The earlier reviews below describe the state at the time of each check. This record contains pre-deployment results. Verify [the case studies page][final], both articles, 15 imported passages and a live citation after release. The Canvas submission is separate.

### Four corrections

- **Existing UFW rules.** At `eb33f48`, “show my UFW rules” in a three-part question retrieved FW-preview (0.628) ahead of FW-setup (0.625). Ping offered a proposed HTTP rule instead of showing active rules. For explicit firewall tasks, [retrieval](../app/rag_store.py) now excludes competing UFW topics before selecting matches. Inspection, preview and application profiles use distinct evidence. Both keyword and vector search apply the filter. This preserves the 0.30 cutoff and three-passage cap.
- **Command checks.** [Reply validation](../app/features/evidence.py) compares terminal lines, common inline and prose commands and selected field labels to the cited text. Synthetic cases exercise supported and unsupported commands, including a substituted interface placeholder. This checks literal text. It cannot determine whether all advice is appropriate for a particular machine.
- **Current machine.** Contracted questions and requests such as “Can you tell me my gateway?” now trigger the access warning. Simulated replies that assign the guide’s example IP to the user are withheld. The earlier live reply to “What's my default gateway?” already gave a warning, but the earlier validator let a simulated incorrect reply through.
- **Route terminology.** One earlier reply ended with a misleading analogy. The instructions now identify the router after `via` as the next hop and `src` as the preferred local source. Common phrases equating the next hop with the final destination are rejected.

The [regression tests](../tests/test_ping_evidence.py) use synthetic inputs, including a near tie based on measured scores. An intermediate live run withheld a gateway reply. A diagnostic run produced an unnecessary second command with a placeholder missing from the excerpt. The revised prompt asks Ping to stay on the requested task and copy commands literally. Detection is limited to recognized wording and command formats. Review citations before acting.

### Final local results

Codex ran `python -m scripts.check_routing --live --technical --demo --variations` against a temporary database. All 12 checks passed. The [comparison record](review/ping-final-local-2026-12-18.json) includes four earlier replies from `eb33f48` and all 12 final responses. Both three-part questions produced the three requested commands with corresponding citations. The five separate keyword prompts also passed.

| Additional wording | Final evidence | Observed answer |
|---|---|---|
| What's my default gateway? | NET-gateway | Stated that Ping cannot inspect the VM, then explained how to check locally. |
| Show UFW rules, open a sudo shell and check the default route | FW-setup 0.625, SUDO-root-shell 0.611, NET-gateway 0.643 | Gave `sudo ufw status numbered`, `sudo -i` and `ip route show`. The separate preview prompt still produced the dry-run example. |
| Check the gateway and find out who won Wimbledon | NET-gateway | Answered the supported portion and declined the sports question. |
| Difference between via and src | NET-gateway | Identified the next hop and preferred local source without equating the router with the final destination. |

The HTML view supplies the sudo authorization reminder even when generated text omits it. Passing the saved checks does not ensure identical future model responses.

Full `python studio.py check` results for the final wording changes:

- Linux Docker with Python 3.12 passed 170 foundation, 21 contract and eight browser tests (199 total).
- Local Windows passed 167 foundation, 21 contract and eight browser tests (196 total). Two platform cases skipped. WinError 1314 prevented creating a temporary symlink in `test_revision_does_not_read_symlinked_private_file`. Linux passed that test. Black and Pylint passed on both platforms.
- Chromium replayed all 12 saved responses at 320, 390 and 1280 px. The local template showed the expected import links and matched actions without horizontal overflow.

## December 18, 2026 · Earlier PR #15 review

The portfolio and Ping are consolidated in [draft PR #15][chat]. [Actions for the initial consolidated commit](https://github.com/edgaroj52218/my-app-studio/actions/runs/50235385141) passed on Linux and Windows at `69024b4`. Those jobs predate this correction. Check [the latest PR checks](https://github.com/edgaroj52218/my-app-studio/pull/15/checks) separately. Merge, deployment and a Canvas change remain pending. The last anonymous check on December 18 returned 404 on the three new portfolio paths and found five passages on the host. The intended URL after a verified deployment is [Case studies][final].

### Reproduced regression and correction

Codex reran the December 11 three-action question locally against the 15-passage collection. The whole-question search selected FW-setup, NET-gateway and FW-profiles. SUDO-root-shell scored 0.383 and ranked sixth. It cleared the cutoff but missed the top three. The answer omitted the shell command. The earlier simulated test supplied its own rankings, so it could verify the plumbing without detecting this change in relevance.

The app now embeds two or three recognized independent actions in one batch, keeps the strongest match per action at or above 0.30 and combines repeats. Source cards identify the matched actions. A shared card displays their highest score. Single searches still take the top three. Context-dependent follow-ups and unrecognized phrasing can still produce one search. The [offline regression](../tests/test_ping_evidence.py) replays the ranking problem with synthetic vectors and checks duplicates, unmatched actions, citations, the machine-access warning and retry limits.

### Local live evaluation

The [December 18 record](review/ping-demo-local-2026-12-18.json) includes the earlier incomplete reply and the eight final API responses, scores and import links. Codex ran `python -m scripts.check_routing --live --technical --demo` with live OpenAI calls, temporary SQLite and synthetic questions. These are local results. The hosted quota was untouched.

| Question or task | Top evidence and cosine | Observed result |
|---|---|---|
| Next hop without a more specific route | NET-gateway 0.375 | Explained the default route and cited the gateway guide. |
| Gateway versus source and actual VM | NET-gateway 0.670 | Explained both fields, explicitly stated the access limit and gave a local check. The application can supply that warning. |
| Upstream DNS | DNS-resolver 0.733 | Used `resolvectl status` and distinguished the local stub from the upstream server without inventing a field label. |
| SSH snippet precedence | SSH-config 0.733 | Included the qualification for most directives, authorized syntax checking and the limit of that check. |
| UFW preview | FW-preview 0.864 | Gave the dry-run command. The HTML view adds the sudo permission reminder. |
| Exact gateway question | NET-gateway 0.675 | Identified `ip route show` and the address after `default via`. |
| Inspect firewall, open a sudo shell, find gateway | FW-setup 0.567, SUDO-root-shell 0.611, NET-gateway 0.522 | All three commands and IDs appeared with the corresponding step. Scores here are per action. |
| Who won Wimbledon? | No qualifying hit | Returned no model or answer. |

In an intermediate run the app withheld an unverified gateway draft. Ping now allows one correction using the same evidence if initial generation finishes in under eight seconds. A correction can add a paid generation call within the same daily slot. A rejected answer leaves the sources visible. The tests check that a slow rejection gets no retry. The live record captures the final API output, without individual provider attempts.

The final live run passed all eight checks. The five offline keyword prompts also found their expected passages. Codex replayed the eight saved replies through the local template in Chromium at 320, 390 and 1280 px, verified import targets and action labels, and found no horizontal overflow in the page or chat log. This replay used saved responses and emulated viewport widths.

### Full local checks

Black and Pylint passed on both platforms. The full `python studio.py check` in Linux Docker with Python 3.12 passed 154 foundation, 21 contract and eight Chromium tests (183 total). Local Windows passed 151 foundation, 21 contract and eight Chromium tests (180 total). Two platform cases skipped and Windows denied the temporary symlink in `test_revision_does_not_read_symlinked_private_file` with WinError 1314. That test passed on Linux. Neither the test nor system permissions were changed.

## Original audit and historical evidence

December 17, 2026 · AI-assisted review of local `codex/revise-review` at `217817c` plus the uncommitted article changes. The requested Canvas Individual Final instructions take priority. The [demo guide][demo], [milestones][dates], [portfolio brief][portfolio], [individual brief][rag], [group brief][group] and [technical handout][technical], [quality][quality], [AI use][ai] and [feedback][feedback] guides inform the checks below. Presentation scheduling is separate from submission status.

**Release boundary.** GitHub [main at inspection][main] already had the group article. This checkout was based on the earlier PR #14 merge plus chat work, with a stale local `origin/main`. The public group page has been brought into this checkout and updated. The three individual pages were absent on both revisions. [PR #15][chat] was open with a different head SHA from the local chat commit. Treat the chat and the articles as separate release decisions. No deployment or submission is implied.

## Canvas and the portfolio

| Requirement | Status | Evidence or exact gap |
|---|---|---|
| One direct page linking two distinct articles | Satisfied locally | `/projects/case-studies` links `/projects/portfolio` and `/projects/linux-networking-assistant`. The homepage links the index in Selected projects. IT490 Systems Integration also appears there as a third case study. The earlier `/projects/is373-individual` path redirects to the professional URL. |
| Public final URL and submission | Not satisfied | All three hosted paths returned 404 on Dec 17. The reported prior hand-in was the records repository. After an authorized release, verify [the intended URL][final] anonymously. A late URL change is an instructor/Canvas decision. |
| Explain problem, choices, own work, AI help, review issues, checks, changes, product and code links | Satisfied locally | Both articles link real issues and the merged [PR #14][pr]. No private reflection or résumé file was added. |
| Demonstrate hosted products together, open citation, explain an unsupported answer and a personal decision | Unverified | Oral demonstration remains. Explain the evidence in your own words and leave time for questions. The current host has a single-question form. |
| Slides, standalone hosting article, extra frameworks | Not applicable or optional | No need to complete the separate deployment case study for this final. |
| Three original employer records, at least two families | Satisfied | [Employer research][jobs] names Essex County College Network Aide, Capital Group Technology Support Analyst I (2027) and Vultr Technical Support Specialist, with URLs, locations, duties and skills. Original record reports all three read. Current rechecks below have limits. |
| Entry-level example and qualifications | Partially satisfied | Campus Analyst I is the early-career example. The work arrangement, eligibility and required/preferred split need confirmation against Capital Group’s own posting. A job title does not establish personal eligibility. |
| Forward Deployed Engineer reference | Partially satisfied | Absent in the original record. A supplemental AI source check appears below. Edgar’s own comparison to the selected role is unverified. |
| Per-posting dates, eligibility, skill evidence, gaps, dated action | Partially satisfied | Edgar confirmed that on November 30, 2026 he searched Indeed and LinkedIn and opened all three original postings (Essex County College, Capital Group and Vultr). [Comparison and evidence][mapping] cover skills and gaps across roles. Complete the eligibility, required/preferred distinctions and dated next actions from actual evidence. |
| Choose reader, role and layout | Satisfied | [Career directions][directions] compare network administration with broader support. [Layout comparison][layouts] weighs scan time and depth for the same content. A short overview and dedicated articles serve IT hiring managers and technical recruiters. |
| Map three duties to work | Satisfied | Connectivity troubleshooting → IT490 UFW and four VMs. User guidance → group match explanations and links. Documenting solutions → Linux commands, source lines and reproducible checks. These are project examples, not proof of enterprise support experience. |
| Individual and team case studies, ownership | Satisfied locally | IT490 describes UFW and PHP session checks through RabbitMQ. [Review 4][record] also links the PHP/CSS commit. The exact firewall rule and before/after network result lack a saved trace. Avoid inventing an incident. Group attribution and live differences are below. |
| Public links, résumé request, GitHub and LinkedIn | Partially satisfied | Anonymous product paths checked. GitHub profile and IT490 repository responded. LinkedIn is the contact route and the old PDF returned 404. LinkedIn refused automated verification (GET 999). Confirm the profile opens in a normal browser. A 404 cannot erase historical Git copies. |
| Readability, focus, labeled inputs, keyboard and narrow layout | Satisfied for checked cases | See local Chromium results below. Physical-device and assistive-technology use remain unverified. |
| Peer task, useful change, retry | Satisfied with limits | [Issue #9][nine] → guest/member menu and résumé change. [Issues #12][twelve] and [#13][thirteen] → multiple hits and a cutoff regression. All closed via [PR #14][pr]. [Review 4][record] records successful peer retries as Edgar’s summaries. Exact skill named, peer wording and independent retry comments are unavailable. |
| Private reflection | Unverified | Keep it private. No inference about completion from its absence in public evidence. |

### Employer checks supplementing the original record

These are Codex checks on **December 17**, separate from the student’s earlier research. See the [career handout][career].

- [Essex Network Aide][essex] lists network troubleshooting, service requests and record keeping. Minimums include an associate degree and network/support experience. Network+ or equivalent coursework and enterprise equipment experience are preferred. US work authorization is required without sponsorship. The record lists Newark, NJ.
- [Capital Group, New York][capital] returned HTTP 429. A [reposted description][copy] supports campus-level experience, resolving connectivity problems, escalating tickets and improving instructions. Confirm dates, level, on-site/travel and eligibility from the original before claiming a match.
- The [Vultr corporate link][vultr] returned 403. The [employer’s listing with the same job ID][ashby] identifies a US remote role, alert triage, troubleshooting from logs, escalation and support documentation. Qualifications include Linux command-line and networking familiarity. Do not infer sponsorship or hiring status.
- The course’s [OpenAI FDE reference][fde] describes customer discovery, system design and production delivery in San Francisco, hybrid with travel up to 50%. It seeks 5+ years of relevant experience. The comparison is between owning customer deployments and diagnosing support incidents. This is an experienced-role reference. It was not an input to Edgar’s original decision.

## Linux assistant

| # | Requirement | Status | Evidence and limits |
|---|---|---|---|
| 1 | Permitted content | Satisfied | [Five JSON records and two license files](../app/data/) identify four Ubuntu OS guides (CC BY-SA 4.0) and sudo-rs (MIT). The local index now contains 15 passages. |
| 2 | Stable IDs | Satisfied | Retained all five original passage IDs across NET, FW and SUDO. Added ten passage IDs, including the new DNS and SSH sources. Each ID identifies a SQLite row and an import anchor. |
| 3 | Origin, revision and location | Satisfied | Dec 17 refresh records publisher, URL, commit, file blob, transformation and source lines. The [previous gateway citation][gateway] remains in historical traces. The refreshed guide uses [lines 222–234](https://github.com/canonical/ubuntu-os-documentation/blob/6306f658ad65cb7df98c1b7ef0648cada005448b/docs/explanation/networking/configuring-networks.md#L222-L234). |
| 4 | Preparation and parsing | Satisfied | Manually selected examples and adapted summaries by task. Python parses bundled JSON at startup. The app has no web crawler. Authoring is responsible for semantic duplicates. |
| 5 | Repeat import and invalid data | Satisfied for tested cases | Unchanged snapshot preserves data and vectors. Duplicate ID fails the primary key and the transaction rolls back. [Tests](../tests/test_individual_final.py) also check full-text results after rollback. |
| 6 | Changes and stale vectors | Satisfied | [Store](../app/rag_store.py) compares serialized sources plus encoder name. A changed and removed passage fixture rebuilt both indexes, cleared vectors and retained usage. Renaming the encoder also changes the snapshot by inspection. |
| 7 | Real document and query embeddings | Satisfied | The Dec 17 hosted API used vector search for both questions. The source register showed five stored document vectors. |
| 8 | Persistent vectors and metadata | Satisfied | SQLite chunks hold vectors as JSON and pinned URLs. The manifest holds the snapshot and import timestamp. [Compose](../deploy/compose.yaml) mounts the runtime volume. A production restart was not performed. |
| 9 | Retrieval and source-supported generation | Partially satisfied | Dec 18 recovered all three tasks. The app checks common inline commands and some quoted output labels against the cited text. It cannot verify all claims, prose or code blocks. |
| 10 | Inspectable citations | Satisfied for checked cases | The UI builds links from retrieved rows. Playwright opened a stored gateway passage. Pinned texts were checked through GitHub. Inline bracketed IDs are generated text, distinct from actual source links. |
| 11 | Insufficient evidence | Partially satisfied | Zero hits skip generation. The [earlier retest][localrouting] left VM access implicit. Recognized current-setting questions now get an explicit limitation and the app withholds detected example IPs for those questions. Other wording can escape detection. |
| 12 | Vector versus graph | Satisfied | [Research][comparison] considers both. Natural-language commands fit direct comparison of 15 embeddings. A graph needs explicit nodes and relationships, useful for topology questions if real topology exists. |
| 13 | Keyword versus vector | Satisfied for small comparison | Same questions across the local FTS5 baseline and historical vector runs below. Different dates and versions preclude a controlled performance claim. |
| 14 | Bounded choices | Satisfied | See top-one versus top-three evidence coverage and task versus character boundaries below. |
| 15 | Server-side credentials and privileged operations | Satisfied for checked scope | Key read server-side. Startup imports trusted files. Public GET is inventory only, POST returns 405. Current database role controls admin views/API. No production secrets inspected. |
| 16 | Limits | Satisfied | 400 characters per question, up to three prior exchanges, 1,200 characters per reply, 350 output tokens, 20-second provider timeout. Shared 12 slots per database per UTC day, charged before search. A slot can trigger multiple calls. No per-user fairness or total HTTP rate guarantee. |
| 17 | Repeatable setup and hosting | Partially satisfied | [Setup](../README.md#run-locally), Dockerfile, workflow, volume and historical release verified. Current products responded. The new articles and local chat have no verified deployment. Exact running SHA and current quota are unknown. |
| 18 | Actual evaluation | Satisfied for recorded coverage | Ten distinct questions across live traces. Five were tested on the expanded index. Each result applies to the build and environment indicated. |

## Expanded local index · December 17

Codex fetched the original Ubuntu Server networking and firewall documents again. Their [migration notice](https://github.com/canonical/ubuntu-server-documentation/blob/511468a406fc302685b4d8bdac8a2ca1fbf26814/docs/explanation/networking/configuring-networks.md#L7-L19) points to Ubuntu OS documentation. The refresh used [Canonical’s new repository](https://github.com/canonical/ubuntu-os-documentation/tree/6306f658ad65cb7df98c1b7ef0648cada005448b) and [its license](https://github.com/canonical/ubuntu-os-documentation/blob/6306f658ad65cb7df98c1b7ef0648cada005448b/LICENSE). The [sudo-rs manual](https://github.com/trifectatechfoundation/sudo-rs/blob/86f38748ccf4cb3097d5b95fc0c54b0f9948126f/docs/man/sudo.8.md) moved from version 0.2.15 to 0.2.16. Its MIT license text matched the local copy. All 15 cited ranges were checked for their corresponding command, option or configuration file. This is a manually selected snapshot.

In the first keyword run, the single-interface question matched the interface list. Naming IPv4 and IPv6 in the single-interface heading resolved the mismatch. [Regression tests](../tests/test_individual_final.py) cover one prompt per passage. The three-part question now retrieves only SUDO-root-shell in keyword mode. The one-hit preview still cannot cover all three tasks.

At 23:37 Eastern, `python -m scripts.check_routing --technical --live` ran once locally after the free checks. [Full questions, answers, rankings and source links](review/linux-expanded-local-2026-12-17.json) record five HTTP 200 responses from the local app with real OpenAI embeddings and GPT-4o mini. Each answer cited its expected passage. The same five prompts returned those top IDs in keyword mode. No hosted quota was used.

| Question | Expected and actual first hit | Cosine | Evidence review |
|---|---|---:|---|
| Next hop without a more specific match | NET-gateway | 0.375 | Explained fallback and marked the next hop as an example. |
| Example gateway versus source and current VM | NET-gateway | 0.670 | Distinguished the addresses, cited the guide and Netplan and suggested checking the VM. It left the lack of direct access implicit. |
| Upstream DNS server behind a local stub | DNS-resolver | 0.733 | Used `resolvectl status` and distinguished the local stub from the upstream resolver. |
| SSH snippet precedence and validation | SSH-config | 0.733 | Explained first-value precedence for most directives and `sudo sshd -t`. It qualified the limits of a syntax check. |
| UFW preview without applying changes | FW-preview | 0.864 | Showed `sudo ufw --dry-run allow http` and explained the lack of rule changes. |

The SSH and firewall answers omitted the permission reminder. The UI now supplies that reminder for replies containing `sudo `. This leaves the original model output visible in the JSON. Only these five prompts received a live check on the expanded index. Historical evidence below applies to the earlier five-passage index.

## Earlier evaluation table

Dates are in December 2026. Scores rounded to three decimals unless testing the boundary. Results summarize actual responses. Follow the linked JSON for full wording and passages. “Pass” applies to the named evidence or behavior. A command can pass while a qualification is missing.

| Question and category | Expected evidence | Retrieved IDs and cosine | Actual answer or abstention and citation support | Result | Date, environment, provider |
|---|---|---|---|---|---|
| How can I check the default gateway on my Ubuntu VM and identify its address in the output? · practical, exact phrase | NET-gateway | NET-gateway 0.689 in each | `ip route show`, then 10.102.66.1 after `default via` in the guide. The attached passage supports both. | Pass, six saved assertions each | Dec 1 [local][local] and [hosted][hosted], live OpenAI |
| how do I switch from sudo user to root user? · alternate wording for login shell | SUDO-root-shell | SUDO-root-shell 0.485 | `sudo -i` starts a root login shell. Passage assumes authorization, which the response leaves implicit. | Pass for command, caveat omitted | Dec 1 [local][admin], live OpenAI |
| How do I set up ufw? · exact term | FW-setup | FW-setup 0.673 | Allow actual SSH port first, then enable and check numbered status. Commands supported. The illustrative numbered output is absent from the excerpt. | Pass for commands, output unverified | Dec 1 [local][admin], live OpenAI |
| How do I inspect the firewall rules, open a sudo shell and find the gateway? · multi-source | FW-setup, SUDO-root-shell, NET-gateway | NET-gateway 0.537, FW-setup 0.530, SUDO-root-shell 0.390 | `sudo ufw status numbered`, `sudo -i`, `ip route show`. All three IDs cited and found in the import view. Authorization left implicit. | Pass for three commands and citations, caveat omitted | Dec 11 [hosted][four], live OpenAI |
| Who won Wimbledon? · unsupported | None | None, no returned scores | No close match, null answer and model. No sports evidence or citations. | Pass | Dec 11 [hosted][four], live vector search, no generation |
| Which next hop does traffic use when no more specific path matches? · paraphrase | NET-gateway as closest relevant example | None, no returned scores | No close match. No generation or citations. The excerpt illustrates a default route but does not explain the general routing rule. | Fail for retrieval, pass for abstention | Dec 17 [hosted][routing], live vector search |
| How does the gateway address differ from the source address in the example default route, and which gateway is my VM using right now? · relationship and partial evidence | NET-gateway plus explicit uncertainty about the actual VM | NET-gateway 0.547, NET-interfaces 0.312, NET-address 0.303 | GPT-4o mini distinguished the sample addresses and gave `ip route show`, then claimed the VM uses 10.102.66.1. [NET-gateway][gateway] supports the example only. | Pass for retrieval, fail for grounding | Dec 17 [hosted][routing], live OpenAI |
| Same three-part question · ranking fixture | All three IDs in prompt and UI | FW-setup 1.0, SUDO-root-shell 0.8, NET-gateway 0.30 | Fixture cites all three. Checked prompt passages, links, score display, top hit and vector reuse. | Pass for wiring | Dec 17 [local test][tests], mocked embeddings and generation |
| Who won Wimbledon? · cutoff fixture | None | All five simulated at 0.2999, none returned | No answer or sources. Generation would fail the test if called. | Pass | Dec 17 [local test][tests], mocked embeddings |
| Which IP is on my actual VM right now? · model refusal fixture | No observed machine data | FW-setup, NET-address, NET-gateway under a forced three-way result from five tied vectors (1.0) | Mock model says the imported passage does not answer the question. Test checks the status, refusal and three sources, not model judgment. | Pass for presentation | Dec 17 [local test][newtests], mocked embeddings and generation |

The [peer retry summary][record] covers the three-part and Wimbledon questions. No scores or quotations are attributed to peers. The earlier [Docker prototype][prototype] used a different corpus and is excluded from these results.

### Baseline and bounded comparisons before the routing note

Codex ran [the actual answer function](../app/features/rag.py) with the key absent against a new temporary SQLite index on Dec 17. FTS5 uses stemmed terms with a BM25 heading weight of three and passage weight of one. No cosine scores or generated answers exist in this mode.

| Same prompt or probe | Keyword result | Evaluation |
|---|---|---|
| Gateway, root shell, UFW above | NET-gateway, SUDO-root-shell, FW-setup respectively | Pass for the expected IDs on three separate requests |
| Three-part question | FW-setup only | Fail for complete coverage, one of three. The Dec 11 vector run returned all three. |
| Wimbledon | No hit | Pass for no evidence |
| Which next hop does traffic use when no more specific path matches? | FW-setup | Fail for intended NET-gateway. A word match can be misleading. |
| Which address is my VM actually using as its gateway right now? | NET-gateway | Relevant guide, no answer. A sample cannot determine this machine's configuration. |

1. **Retrieval depth.** Truncating the saved Dec 11 ranking to the first row would supply only the gateway. Using all three supplies all three commands. This is an inspection of the same ranking, not a new single-hit model run. More context also admits less relevant passages.
2. **Chunk boundary.** The original Ubuntu excerpt in NET-gateway was 306 characters. In a local split at 100 characters the first chunk ended with `defa` and the next began with `ult via 10.102.66.1`. The selected task boundary keeps command and route together. This illustrates the loss of context. Model accuracy was not measured in this comparison.

**How to reproduce with approval.** Submit each exact Dec 17 question separately to `POST /api/rag/ask` as JSON with only the `question` field. Confirm `mode` is `Vector search`, inspect `hits` for IDs and scores, then compare `answer` against each returned passage. Keyword preview cannot validate vector retrieval. An empty list reveals no raw scores below the cutoff.

### Local changes and repeatable routing checks

The original Ubuntu excerpt shows a default route without explaining when it applies. Codex added a separately labeled note to [NET-gateway](../app/data/ubuntu-networking.json) using [RFC 1812 §5.2.4.3](https://www.rfc-editor.org/rfc/rfc1812.html#section-5.2.4.3) and the [Linux ip-route manual](https://man7.org/linux/man-pages/man8/ip-route.8.html#DESCRIPTION), checked December 17. The original excerpt and line references are preserved. Both search modes index the expanded passage. The app rebuilds the index on startup after a source change and embeds passages on demand. The five passage IDs, models, three-hit limit and 0.30 threshold remain unchanged.

The updated system prompt tells the model to separate example values from machine state and explain which evidence is missing. A visible message also tells users the assistant cannot inspect their machine. Check that the first answer explains default-route selection. The second should distinguish the example gateway (`via`) from the preferred local source (`src`) and withhold any claim about the actual VM until the user supplies its own `ip route show` output.

On December 17, `python -m scripts.check_routing` sent the two exact hosted questions to the local API in a temporary database. Both returned HTTP 200, keyword preview and NET-gateway first, verified against the import page. The first previously matched FW-setup in keyword mode. The other six baseline keyword probes retained their earlier outcomes. Keyword mode provides no vector scores or generated answers.

### December 17 local live retest

At 23:12 Eastern, Codex ran `python -m scripts.check_routing --live` once with Edgar’s approval. Both questions exactly matched the [hosted prompts][routing]. The [local trace][localrouting] records HTTP 200 for both, vector search with `text-embedding-3-small` and generation with `gpt-4o-mini`. The script used a temporary SQLite database. It exited 0. The checks below include a separate comparison of each answer to the evidence.

| Question | Local cosine ranking | Answer and evidence review |
|---|---|---|
| Next hop when no more specific path matches | NET-gateway 0.375 | Retrieval passed at 0.30. The answer explained fallback routing, showed the example and cited NET-gateway. The note supplies the selection rule missing from the original excerpt. |
| Example gateway versus source and current VM gateway | NET-gateway 0.670, NET-interfaces 0.312, NET-address 0.303 | Retrieval and address distinction passed. The answer labeled both example addresses and suggested `ip route show` without asserting a current gateway. It omitted an explicit statement of uncertainty and an inline passage ID. |

All returned IDs and pinned URLs matched the local import page. A successful script exit checks the expected mode, top hit, import lookup and generated response. It does not establish that every claim is supported. Both the evidence and instructions changed, so the run cannot isolate the effect of either change on generation. One run per prompt does not establish consistency or hosted behavior. See the [PowerShell instructions](../README.md#recheck-both-routing-questions-locally) for reproduction.

## Group case study

**Satisfied for the article.** The [team repository][team], [IT Support record][support], [Edgar’s frontend PR][frontend], [prototype checks][prototypechecks], [integration notes][integration] and [dashboard PR][dashboard] distinguish the student form, result explanations, links, empty/error states, two drafts, IT Support review and matching safeguard from the other team members’ backend, editorial, hosting and dashboard work. The recorded title is Software Developer. Search uses TF-IDF and cosine over published sections with BLS sources. [Issue #5][five] is closed and [PR #7][seven] merged. The original local fix `08d02d3` and PR head `6bc8c4b` have identical matching and integration-test changes.

**Partially satisfied across hosts.** Dec 17 read-only API checks found six published pathways, 39 chunks and eight sources on the [enhanced demo][enhanced]. It ranked IT Support first for “fixing computers and helping people” and “helping people troubleshoot computers”, returning two and three matches respectively. “Walking” and “baking bread” gave no results. The [original demo][original] still matched “walking” to IT Support, returned only IT Support for the two relevant queries and no result for “baking bread”. The exact running Git revisions, physical-phone checks and actual student task success remain unverified. No group files were changed.

## Verification log

### December 18 · Ping send recovery

The student reported a stuck Send button locally. Codex reproduced one cause in Chromium using the previous chat script with the new template. The script tried to update a removed progress element after disabling Send. No POST reached the server. The browser cache in the student's actual tab was not inspected.

The page now requests a versioned script that the browser revalidates. Separate tests simulate a stalled POST and verify that both Stop waiting and a 75-second timeout restore the draft and allow resending. On the running local server, a greeting, one real GPT-4o mini DNS reply and a thank-you all returned HTTP 200. The technical reply took 2.8 seconds. Enter and Send worked in sequence, and the controls reset after all three replies.

Local `python studio.py check` fingerprint `71c7acacf6b257f0610af9080877c240e8c4b81768b80a05685f035bd1b03cdd`. Black and Pylint passed. Windows still denied symlink creation with WinError 1314. Both platforms passed all eight browser tests.

```text
Linux, exit 0
135 passed, 8 deselected, 1 warning in 13.70s
21 passed, 1 warning in 13.70s
8 passed, 135 deselected, 1 warning in 13.94s

Windows, exit 1
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 132 passed, 2 skipped, 8 deselected, 1 warning in 21.38s
21 passed, 1 warning in 11.28s
8 passed, 135 deselected, 1 warning in 19.99s
```

### December 17 · Ping conversation

Codex ran a [synthetic DNS conversation](review/ping-dialogue-local-2026-12-17.json) through the local API in three revisions. Each run used two scripted replies and three live model turns, totaling nine model-enabled requests plus document embedding batches. Each temporary database had its own quota. These checks did not use the hosted service.

The first prompt produced the same closing question in every technical reply and no inline citations. Supplying citation labels for the current turn, removing generic closing questions and giving short style examples changed the results. The last three replies had 36, 33 and 33 whitespace-separated words. Each cited its first-ranked guide. These are observed results for this conversation only.

| Input or follow-up | Last run | Manual review |
|---|---|---|
| Is my laptop talking to itself at 127.0.0.53? | DNS-resolver · 0.491 | Explained the local resolver and offered a check. |
| How do I see the real upstream server? | DNS-resolver · 0.398 | Cited the correct command. The “DNS Servers” output label is visible in [Ubuntu’s separate example](https://ubuntu.com/server/docs/_/downloads/en/latest/pdf/#page=330) but absent from the retrieved excerpt. |
| What if /etc/hosts and DNS disagree? | NET-nss · 0.700 | Explained the default preference and how to verify lookup order. |

Chromium replayed the five final turns at 320, 390, 768 and 1280 px. It verified the history sent by the browser excluded local small talk and checked the visible citations and source links. The starter test initially tried to read a hidden option after the menu closed. Reading its prompt before selecting it lets the test verify both the collapsed menu and the filled message field.

Final local `python studio.py check` at fingerprint `e5027d4da2721f70ca7554b42364eec9f6240dc6116e592c749150653cb28720`. Black and Pylint passed. Windows again denied symlink creation with WinError 1314. Linux passed the same test.

```text
Linux, exit 0
135 passed, 6 deselected, 1 warning in 8.69s
21 passed, 1 warning in 5.45s
6 passed, 135 deselected, 1 warning in 9.55s

Windows, exit 1
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 132 passed, 2 skipped, 6 deselected, 1 warning in 13.50s
21 passed, 1 warning in 6.18s
6 passed, 135 deselected, 1 warning in 12.17s
```

### December 17 · expanded source collection

The five-question live check used fingerprint `dde0d9b6e70df23896d668930af42dc254d47ec59881c995110d41381f940ee8`. After the UI and test updates the fingerprint was `65d3c439612ef3d49ba2c97da54e031837bc2f23028fab8b5923defa50b62e44`. Codex replayed all five saved answers and verified the sources, citations, code text and page widths in Chromium at 320, 390, 768 and 1280 px without additional API calls. All 35 focused assistant and article tests passed. Full `python studio.py check` runs passed Black and Pylint. Linux passed all tests. Windows still denied symlink creation with WinError 1314.

```text
Linux, exit 0
133 passed, 5 deselected, 1 warning in 8.81s
21 passed, 1 warning in 5.08s
5 passed, 133 deselected, 1 warning in 9.14s

Windows, exit 1
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 130 passed, 2 skipped, 5 deselected, 1 warning in 14.48s
21 passed, 1 warning in 6.49s
5 passed, 133 deselected, 1 warning in 11.69s
```

### December 17 · visible example values

Studio fingerprint `3a3cb2321961f47d80c7950249275b61f740c665adc97b704db617f91aa58750`. The chat now explicitly warns that the assistant cannot inspect the VM. The [display helper](../app/network_examples.py) marks recognized sample network values in HTML. It cannot determine whether a value matches a visitor’s machine. The source examples come from documentation. No simulated VM was run.

Codex replayed both saved live answers through local Chromium at 320, 390, 768 and 1280 px. Both showed the notice, highlighted example addresses and interfaces, preserved code text and fit the chat width. The check also opened the source passages and case study. Tests cover HTML escaping, ordinary numbers, loopback constants, firewall ports, unaltered user questions and raw JSON. No new provider requests were made.

Local `python studio.py check` passed Black and Pylint. Linux passed all 144 tests. Windows still denied symlink creation with WinError 1314.

```text
Linux, exit 0
118 passed, 5 deselected, 1 warning in 7.33s
21 passed, 1 warning in 5.74s
5 passed, 118 deselected, 1 warning in 8.10s

Windows, exit 1
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 115 passed, 2 skipped, 5 deselected, 1 warning in 11.85s
21 passed, 1 warning in 6.40s
5 passed, 118 deselected, 1 warning in 9.03s
```

### December 17 · after adding the local results to the case study

Studio fingerprint `c7664b1033175d3999918cf2dfafe169a09ca943d52c221661d85a0e44102cc8`. The live run used the preceding fingerprint below. Only the article changed in the app afterward. An offline Chromium replay of the two saved responses through `/rag/chat` verified the expanded Sources panels showed links to every retrieved ID, pinned excerpt and routing reference. The updated page was inspected at 390 and 1280 px. All 27 internal destinations resolved.

Repeated `python studio.py check`. Black and Pylint passed on both platforms. The sole Windows failure was the same WinError 1314 at symlink creation.

```text
Linux, exit 0
115 passed, 5 deselected, 1 warning in 8.62s
21 passed, 1 warning in 5.77s
5 passed, 115 deselected, 1 warning in 9.16s

Windows, exit 1
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 112 passed, 2 skipped, 5 deselected, 1 warning in 15.09s
21 passed, 1 warning in 8.66s
5 passed, 115 deselected, 1 warning in 13.50s
```

### December 17 · IT490 and the expanded gateway passage

Studio fingerprint `1d0474a22048aa33ececb9cc657ba81cbdc6fb876a1fbc55c6fad9101059baed`. Local `python studio.py check` passed Black and Pylint on both platforms. The separate Chromium review checked 27 internal destinations, including fragments. Desktop and mobile views displayed the three case studies. The routing script also passed separate Black and Pylint checks.

```text
Linux, exit 0
115 passed, 5 deselected, 1 warning in 7.17s
21 passed, 1 warning in 4.85s
5 passed, 115 deselected, 1 warning in 7.81s
✅ Full APP-003 checks passed, including actual Chromium.

Windows, exit 1
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 112 passed, 2 skipped, 5 deselected, 1 warning in 15.78s
21 passed, 1 warning in 8.14s
5 passed, 115 deselected, 1 warning in 15.91s
```

Windows denied symlink creation with WinError 1314 before the assertion. Linux ran the test successfully. This is a local environment limitation. No CI or deployment result is implied.

### December 17 follow-up · portfolio wording and partial-evidence instructions

Studio fingerprint `91d143e24d51252ca97d4c64ef8c4675f2941e0aac19bde733da0cf92dd10764`. Repeated `python studio.py check` in both environments. Black and Pylint passed. The new language and provider-instruction tests passed. Local Chromium verified 27 internal destinations and no page overflow at 320, 390, 768 and 1280 px. The hosted case studies index and two article URLs still returned 404.

```text
Linux, exit 0
114 passed, 5 deselected, 1 warning in 7.61s
21 passed, 1 warning in 5.10s
5 passed, 114 deselected, 1 warning in 7.92s
✅ Full APP-003 checks passed, including actual Chromium.

Windows, exit 1
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 111 passed, 2 skipped, 5 deselected, 1 warning in 12.08s
21 passed, 1 warning in 6.24s
5 passed, 114 deselected, 1 warning in 10.46s
```

WinError 1314 still affects only the temporary symlink setup. It does not prevent serving the portfolio. The Linux run covers that test. Verify both required CI jobs before release.

### Earlier December 17 run

**Local · Dec 17.** Studio source fingerprint `3c2caeb6255c38c6fc82709194485c7a3120ef4ced210487d3fb33cbf2772de2`. Existing Windows Python 3.14.7 environment. Initial `.venv\Scripts\python.exe -m pytest -q tests/test_review2.py` returned `9 passed, 1 warning`. The sandbox could not use installed Chromium or reproduce normal Windows ACLs. Running outside it resolved those issues. An initial new test found two valid NET-gateway links. Scoping it to the walkthrough fixed the ambiguous selector. Final `python studio.py check` output excerpts follow.

```text
Windows
27 files would be left unchanged.
FAILED tests/test_studio.py::test_revision_does_not_read_symlinked_private_file
1 failed, 109 passed, 2 skipped, 5 deselected, 1 warning in 18.94s
21 passed, 1 warning in 8.50s
5 passed, 112 deselected, 1 warning in 13.02s
```

Windows returned exit 1. WinError 1314 prevented creating the temporary symlink before the assertion. The two skips apply to POSIX permissions and socket restart behavior. Retest in an environment with symlink creation permission. No checks were weakened.

**Local Linux · Dec 17.** An isolated disposable `python:3.12-slim` container received the working application, tests and tooling with pinned requirements, Git and headless Chromium. It ran `python studio.py check` and exited 0.

```text
27 files would be left unchanged.
112 passed, 5 deselected, 1 warning in 15.73s
21 passed, 1 warning in 7.47s
5 passed, 112 deselected, 1 warning in 18.49s
✅ Full APP-003 checks passed, including actual Chromium.
```

Black and Pylint passed on both. The warning is Starlette's TestClient deprecation for httpx. The suite separates non-browser and browser tests. Journeys cover signup, rejected and accepted login, dashboard, logout, copied-cookie rejection, current member/admin role changes, chat preview and source navigation. The added tests exercise Tab, Enter, visible focus, field labels and public layouts at 360 and 1280 px. A separate local Chromium inspection resolved 27 internal destinations including fragments and found no page-level horizontal overflow on ten public pages at 320, 390, 768 and 1280 px. These are emulated viewports.

**GitHub Actions.** [Run 48624922171][ci] for `51338f7` shows successful Linux, Windows and deploy jobs. No CI run covers these uncommitted changes.

**Hosted · Dec 17.** Read-only requests returned 200 for `/`, `/projects/it490`, `/projects/career-pathway-explorer`, `/rag` and `/rag/import`. The old PDF returned 404 on HEAD. The public assistant showed the single-question form and the import page indicated five stored vectors. At 22:06–22:07 Eastern, Codex sent the two approved [routing questions][routing] once each without prior chat history. Both returned HTTP 200. All three returned IDs and URLs were present on the import page. The service did not report the running SHA. These results predate the local prompt change.

[demo]: https://github.com/kaw393939/is373-studio/blob/main/docs/demo-days.md
[dates]: https://github.com/kaw393939/is373-studio/blob/main/docs/course/milestones.md
[portfolio]: https://github.com/kaw393939/is373-studio/blob/main/docs/projects/portfolio.md
[rag]: https://github.com/kaw393939/is373-studio/blob/main/docs/projects/individual.md
[group]: https://github.com/kaw393939/is373-studio/blob/main/docs/projects/group.md
[career]: https://github.com/kaw393939/is373-studio/blob/main/docs/handouts/career-research.md
[technical]: https://github.com/kaw393939/is373-studio/blob/main/docs/handouts/database-rag-research.md
[quality]: https://github.com/kaw393939/is373-studio/blob/main/docs/process/quality.md
[ai]: https://github.com/kaw393939/is373-studio/blob/main/docs/process/ai.md
[feedback]: https://github.com/kaw393939/is373-studio/blob/main/docs/process/github-feedback.md
[main]: https://github.com/edgaroj52218/my-app-studio/commit/51338f7dd74e9b569522bbb5d8492608c80b817e
[chat]: https://github.com/edgaroj52218/my-app-studio/pull/15
[pr]: https://github.com/edgaroj52218/my-app-studio/pull/14
[nine]: https://github.com/edgaroj52218/my-app-studio/issues/9
[twelve]: https://github.com/edgaroj52218/my-app-studio/issues/12
[thirteen]: https://github.com/edgaroj52218/my-app-studio/issues/13
[ci]: https://github.com/edgaroj52218/my-app-studio/actions/runs/48624922171
[final]: https://edgarstevenojeda.site/projects/case-studies
[routing]: review/linux-routing-2026-12-17.json
[localrouting]: review/linux-routing-local-2026-12-17.json
[jobs]: https://github.com/edgaroj52218/is373-individual-projects#employer-research
[directions]: https://github.com/edgaroj52218/is373-individual-projects#career-direction-comparison
[mapping]: https://github.com/edgaroj52218/is373-individual-projects#employer-requirements-and-portfolio-evidence
[layouts]: https://github.com/edgaroj52218/is373-individual-projects#portfolio-layout-comparison
[record]: https://github.com/edgaroj52218/is373-individual-projects#review-4-portfolio
[comparison]: https://github.com/edgaroj52218/is373-individual-projects#vector-search-vs-graph-search
[essex]: https://essex.peopleadmin.com/postings/4793
[capital]: https://capgroup.wd1.myworkdayjobs.com/en-US/capitalgroupcareers/job/CAMPUS--Technology-Support-Analyst-I--2027-_JR7831
[copy]: https://www.efinancialcareers.hk/jobs-United_States-NY-New_York-CAMPUS_Technology_Support_Analyst_I_2027.id25031121
[vultr]: https://www.vultr.com/company/careers/?ashby_jid=130eac96-6ec0-47fb-b57b-357f9ed799a9
[ashby]: https://jobs.ashbyhq.com/vultr/130eac96-6ec0-47fb-b57b-357f9ed799a9
[fde]: https://openai.com/careers/forward-deployed-engineer-%28fde%29-sf-san-francisco/
[gateway]: https://github.com/canonical/ubuntu-server-documentation/blob/8b5d700d9008122147dce1b5479f8f85bdf791de/docs/explanation/networking/configuring-networks.md#L217-L229
[local]: https://github.com/edgaroj52218/is373-individual-projects/blob/main/linux-networking-check.json
[hosted]: https://github.com/edgaroj52218/is373-individual-projects/blob/main/review2-hosted-check.json
[admin]: https://github.com/edgaroj52218/is373-individual-projects/blob/main/linux-admin-check.json
[four]: https://github.com/edgaroj52218/is373-individual-projects/blob/main/review4-hosted-check.json
[prototype]: https://github.com/edgaroj52218/is373-individual-projects/blob/main/review2-local-check.json
[tests]: ../tests/test_review2.py
[newtests]: ../tests/test_individual_final.py
[team]: https://github.com/edgaroj52218/is373-group-content-system
[support]: https://github.com/edgaroj52218/is373-group-content-system/blob/main/pathways/it-support.md
[frontend]: https://github.com/edgaroj52218/is373-group-content-system/pull/3
[prototypechecks]: https://github.com/edgaroj52218/is373-group-content-system/blob/main/career-pathway/checks.md
[integration]: https://github.com/edgaroj52218/is373-group-content-system/blob/main/docs/final-integration.md
[dashboard]: https://github.com/edgaroj52218/is373-group-content-system/pull/10
[five]: https://github.com/edgaroj52218/is373-group-content-system/issues/5
[seven]: https://github.com/edgaroj52218/is373-group-content-system/pull/7
[enhanced]: https://pathways.fwang-is373.lol/
[original]: https://pathways.mohammedhammoudeh.duckdns.org/
