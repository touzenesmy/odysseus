# Commit map — `ImprovementsDev`

Append-only feature → commit index for the `ImprovementsDev` validation/development branch.
The original Scaffold → DEV mappings are historical port provenance; new upstream work follows
`UPSTREAM-CONVERGENCE.md`, not the superseded `PORT-GUIDE.md` execution plan.
Single-SHA cherry-picks normally carry a `(cherry picked from commit …)` trailer; adaptations
record their source and evidence in the commit or row.

- **Keep-current rule:** append new branch commit(s) here and commit the map in a focused docs
  commit. A map-update commit cannot list itself; when it is the only unlisted commit, the
  historical `entries + 1` relationship is expected, not drift.
- One commit per line, oldest → newest within each group. Detail: `git show <sha>`.
- SHAs are durable under the current no-history-rewrite workflow. Do not regenerate this map
  after a rebase; routine convergence does not rebase. Any exceptional history rewrite requires
  explicit owner approval, an independent backup, and a separately reviewed map correction.
- Raw ahead/behind counts are diagnostic only, never the convergence objective. Judge adoption
  by content, behavior, tests, and preservation of intentional customizations.
- `improvements-20261014` / `Scaffold` and the original chunk-0 base are historical provenance,
  not active branch aliases or a second ledger to keep current.

## A. Deployment scripts & fork tooling (update.sh lineage merged as one adapt commit)

- `d2791f64` ← `a95a6346 5d94c187 3a8c3237 ad262c33 50a5682b dd1528ad 393d7efa 5b485ae3` feat(deploy): merge update.sh lineage + boot.sh + setup.sh system-deps (PORT-GUIDE group A adapt — the 8-commit update.sh lineage lands as one merge onto the base's update.sh)
- `302d2ff9` ← `c0a83ca4` feat: add setup.sh for first-run friend deployment
- `19a2b7f1` ← `3e954dda` Remove port 5053 from service readiness check (old standalone app no longer exists)
- `be60a274` ← `5c750fae` gitignore: block docker-compose-baremetal.* from ever being pushed

## B. Tool policy & model registry

- `5ac969e4` ← `5c74b7d2` fix: disable aggressive low-signal tool gate
- `1a3008ee` ← `da7c4118` fix: add deepseek-v4 family to known context windows
- `58e5ada5` ← `8dae790c` fix: add Kimi model family (k3, k2.7, k2.6, k2.5, k2) to known context windows
- `c1975a97` ← `258e6fd0` fix: add bash to ALWAYS_AVAILABLE tools so it never gets dropped by RAG
- `0492367d` ← `eb861007` fix: force-include bash in toolset when agent-mode bash toggle is ON
- `eac0c24e` ← `53542b72` perf: backport OOM rAF-throttle + stream-delta from PR #4661
- `7921cbe7` ← `b60856e9` fix(vision): detect Qwen3.5 as natively multimodal and de-dupe vision model select

## C. Auto-scroll (#5611)

- `aae43374` ← `5ff068b0` fix: move scrollHistoryInstant after DOM insertion (closes #5611)
- `99614580` ← `09442f1a` fix: auto-scroll — restart smooth-scroll when new content arrives between tool calls (closes #5611)
- `918d9e94` ← `676da1da` fix: lower auto-scroll contentGrew threshold 200→20 + post-finish re-check (closes #5611)

## D. Cookbook serve & hwfit

- `f56f4ebb` ← `bba6bb0d` feat(cookbook): add GPU Layers + Max Tokens serve fields, restore manual cmd
- `130cc012` ← `790eb144` fix(hwfit): stop clamping multimodal LLMs to 4k context
- `c01bdd91` ← `24bdd54b` docs(setup): document Cookbook Serve panel fields and context-clamp behavior
- `96a07020` ← `de8f430d` fix(cookbook): let live server tasks override stale tombstones in running panel

## E. Vision (Qwen3.5 / LM Studio)

- `4cb83018` ← `dae9706e` fix(vision): stop VL timeout on reasoning models, raise caps
- `f23f34e3` ← `779aee5d` revert(vision): stop forcing enable_thinking=false on VL captions
- `22f983a4` ← `cf81047f` feat(vision): make VL timeout/token caps configurable (settings + localmodel conf)
- `1efa330c` ← `5306a8f3` fix(vision): detect llama.cpp multimodal capability so local vision models get direct image input

## F. Docs home & instance map

- `3f4832b9` ← `3f5d5e9d` docs: restore upstream README; move instance map to docs/instance-map.md
- `d128be20` ← `d745a7e1` docs: restructure instance map for Improvements branch (2026-08-20)
- `ff577adc` ← `e3e4bd95` docs(instance-map): update date reference to 2026-08-22
- `9bb503bc` ← `a583af3e` docs(instance-map): record Qwen vs DeepSeek storage parity + serve command for the thinking-reload fix
- `21e0946b` ← `1308f135` docs(instance-map): record Qwen serve context reduction 85096 -> 56000
- `89b45a51` ← `78848ee1` chore: move personal instance-map.md out of repo (kept in ~/localmodel)
- `cfcc3255` ← `7c0db5ef` docs: document agent_stream_timeout_seconds (stream inactivity + per-round wall-clock cap)
- `6c8b690d` ← `1a316f87` docs(specs): document Terminus toolset confinement and intent-derived prompt blocks
- `97c073de` ← `2562751c` docs(specs): consolidate documentation home in specs/
- `47f00fc2` ← `92b07194` chore: gitignore specs/instance/ (personal machine-specific planning docs)

## G. Chat core (KV #4317, Documents toggle, tab recovery, delete whole turn, …)

- `4233aa41` ← `f48d9660` fix(chat): keep KV prefix byte-stable across turns (#4317)
- `9ead135e` ← `74bb6624` Add Documents toolbar toggle + honor ticked bash on light auto-escalation
- `4cc01d1b` ← `00586fe7` docs: document Documents toolbar toggle + ticked-bash exemption
- `dc273a8a` ← `1a8d3c7b` fix(chat): honor ticked bash toggle in the explicit-web-intent strip
- `0258d758` ← `33203f56` fix(chat): restore streaming state on resume so Stop survives a mid-stream refresh (#6233)
- `bea53e08` ← `8ab7c993` test(chat): extend resumeStream sandboxes with streaming-state symbols (3 sandboxes)
- `c9bd8751` ← `21fa94cf` fix(chat): show the specific upload rejection reason once instead of a generic + specific pair
- `3a79fb36` ← `30b648ba` fix(chat): stamp message row ids on DB-served history and user_message_saved so delete/edit persist
- `2cd1210d` ← `496fccef` docs(specs): document chat message row-id contract (dataset.dbId) in specs/chat.md
- `f154c288` ← `1c214181` fix(chat): delete the whole turn, not just the first AI bubble
- `00995492` ← `ba1ad45c` fix(chat): render stored reasoning on reload for all turn shapes
- `faf7a5ae` ← `beb7296a` test(routing): hermetic skill library so agent-loop tests don't hit the approval gate
- `7788d498` ← `8c2e5bec` fix(chat): don't abort healthy streams during prefill (tab-recovery)
- `627d3da7` ← `bbaf66be` chat: probe the server before tab-recovery aborts a frozen stream

## H. Search (degraded SearXNG, FlareSolverr engines)

- `da3b8fe4` ← `d38f45cd` Search: detect degraded SearXNG responses and merge fallback results
- `88c1949d` ← `b041c3b3` docs(.env.example): document SEARXNG_GENERAL_ENGINES engine-pinning override
- `863bce1e` ← `c59837f5` feat(search): FlareSolverr-backed SearXNG engines for CAPTCHA-blocked search
- `83b8b854` ← `008db731` test(search): pre-commit private-data guard + SearXNG engine tests
- `7ab02d59` ← `094098ff` test(search): check every docker-compose file by name pattern, not a hardcoded one
- `f36635c6` ← `1a21106c` docs(specs): document FlareSolverr SearXNG engines in search spec

## I. Voice mode Phases 1–4

- `cb8e57be` ← `817c18bd` feat(tts): add Piper local-CPU provider with voice selection
- `ecdbcf90` ← `08d311cb` docs(specs): document Piper TTS provider and restored settings card (specs/speech.md)
- `642c129a` ← `ac16a26a` feat(voice): add voice mode — hands-free dictation over a VAD WebSocket (Phase 2)
- `00a22779` ← `c9e116f1` docs(specs): document voice mode — VAD WebSocket, STT settings, activation
- `a067c7d9` ← `3fe7a9d7` fix(voice): audit hardening — keep the model load off the event loop
- `3b6a10f9` ← `d70fb747` docs(specs): voice-mode audit — status endpoint contract (settings-only, model check at WS connect)
- `353d0e3e` ← `a6d4f181` feat(voice): full loop — auto-send, spoken replies, barge-in (Phase 3)
- `be45b649` ← `bc0375f7` feat(voice): mic sensitivity — expose the Silero VAD threshold
- `48553494` ← `e74835b2` fix(voice): TTS reads only the reply, never the model's thinking
- `f7feb0d1` ← `54efb57e` fix(voice): TTS off = silence now; barge-in at speech onset, not the transcript
- `9886461c` ← `ac29ed8b` fix(voice): TTS end-flush no longer reads the model's thinking
- `3f57578f` ← `700b4b2b` fix(voice): VAD utterance audio is the original stream, not spliced
- `5b08f5e1` ← `1b28ee0e` docs(specs): speech.md — VAD audio-integrity contract + protocol/status corrections
- `85b1db0c` ← `72a95ce9` fix(voice): audit pass — mic double-capture, TTS cache cap, VAD config clamp
- `de90f7fc` ← `2fa6c130` perf(voice): STT/TTS off the event loop; drop the STT temp file
- `26971d1e` ← `9ea3a9f1` chore(voice): audit round 4 — key the client TTS cache by settings, drop dead code, fix stale comments
- `32399ab3` ← `15e5c2c7` docs(speech): sync spec to implemented state (Phase 4 drift review)
- `7023ba28` ← `07f91402` settings UI: Piper voice downloader (name or .onnx link) + auto-audition
- `b23033b8` ← `0254ad3d` docs(speech): document POST /api/tts/voices/add + the settings UI voice downloader
- `3ee25837` ← `f8e0e679` voice: echo gate — drop mic-captured TTS echo from the transcript path (Phase 3.7)
- `03bdbdc8` ← `5b774702` voice: audit round 5 — echo-gate flag consumption, teardown reset, downloader SSRF + filename hardening
- `fc313568` ← `75d41fd4` docs(speech): round-5 contracts — downloader SSRF + name-charset guard, empty-transcript echo-gate semantics
- `5eb60ff7` ← `4f43bfbc` tooling(voice): audit verifier, make target, detached bg wrapper
- `cdec4106` ← `659a1715` feat(ui): voiceMode — guarded native-host bridge hook (APK v2.9 keep-alive)
- `f62398c4` ← `0b56ae9a` feat(tts): delete Piper voice (UI button + DELETE /api/tts/voices/delete)
- `c9d9066e` ← `2c227891` docs(tts): document POST /api/tts/voices/delete in speech.md route behavior
- `c309b574` ← `6ad2e918` Voice mode: gate the barge-in abort on TTS-audible onsets (phantom-onset cancel fix)

## J. SSE keepalive

- `ba4b663c` ← `11ed6f13` sse: keepalive on main chat/agent streams (proxy-read-timeout fix)
- `5f3cffdc` ← `1928f283` fix(sse): keepalive close-path cancel semantics (await bool + swallowed upstream cancel)

## K. DB hardening (WAL, leak detector)

- `9d2ddf52` ← `2c7d0e75` db: add red-handed write-transaction leak detector (core.db_leak)
- `aa567c60` ← `13f4e95c` db: enable WAL + 30s busy_timeout for SQLite (leaked-lock resilience)

## L. Empty assistant turns / context compaction

- `71fad2a7` ← `8526cc31` fix(chat): keep empty assistant turns out of outbound model context
- `3c3a71cb` ← `95eb18bb` docs(specs): document empty-assistant-turn filter + Moonshot empty-content rejection

## M. NameError fixes (caldav exdate, cookbook HF log)

- `6b6cc102` ← `98c86903` fix: two silent NameError bugs (caldav exdate import + cookbook HF error-log)

## N. env-knob docs

- `13f9dab9` ← `9ac7ae2c` docs(env): document the three speech-model env knobs the reference was missing

## P2. Authority cluster & tool-group buttons (Chunk 2)

- `7eef013e` ← `dd900647` feat(authority): opt-in CONTRACT_CORE_TOOLS recovery grants for unknown intent (ODYSSEUS_CORE_TOOL_GRANTS)
- `476780e9` ← `01cece53` feat(authority): bash button is the only bash gate; opt-out server-home launch guard (ODYSSEUS_ALLOW_SERVER_HOME_LAUNCH)
- `bd3947cd` ← `51a5ab5d` test(authority): keep fork env vars hermetic in structural tests; document fork env vars in env reference
- `ce97546f` ← `383c6ca7` feat(authority): bash button also gates workspace file tools; ODYSSEUS_SHOW_THINKING restores Qwen thinking stream (fork opt-outs, default upstream)
- `a07b64a2` ← `175073ca` feat(authority): tool-group buttons — ODYSSEUS_TOOL_GROUPS-gated per-group grant (BUTTON_TOOLS map)
- `ed4c541c` ← `f4c4681c` feat(chat): ODYSSEUS_SHOW_THINKING also bypasses route-level thinking_mode=off gates
- `42f9a83e` ← `813c982d` feat(authority): manage_memory core floor under ODYSSEUS_CORE_TOOL_GRANTS
- `7b4ddb66` ← `ae57e6be d4925ca4 d76fe821 ce6aeb2f 2e3ba498 abd2713a 934b8366 8184bebf 1fe20ffc` (+static `7d028f48`, +tests `83185b20`) — ADAPTED route cluster: stamp + floor + forced-include + frozen-contract rewrite; strict_chat refs re-anchored (Chunk 3 feature, absent on new base); static lands at final state buster 20261020tg2; RE-VERIFY re-aim of the web-intent bash-guard source pin (multi-line condition on new base)
- `79b3d3f8` — test(tool-groups): §C.2 dedicated matrix — tool-group grants × afecd44d approve-once (10 rows; NEW coverage, no Scaffold origin)

## K. Strict chat mode (Chunk 3)

- `12ca5a64` ← `4c966269` chat: strict chat mode — server-enforced conversation-only turns
- `56b3768f` ← `03f7eb93` chat: strict mode fixes — phone override wins, pill position via existing CSS
- `5b57419d` ← `670b4ca3` fix(chat): strict mode — guard remaining auto-escalations + enforce MCP-off end-to-end
- `8081a7d7` ← `294ceaa4` fix(chat): honor ?strict_chat=1 in the send path (phone strict sessions were running as agent)
- `6de51be2` ← `d10ad733` fix(strict): strict sends died silently — const isPlanMode (client) + missing strict_chat_disabled_tools import (server)
- `b0779827` ← `87ab6200` fix(chat): phone Agent turns were pinned to strict chat by the send path
- (Scaffold `6f267eb0` — fix(cache): index.html chat.js buster parity — landed as an **empty pick**: the new base's strict cluster already carried final-state busters, and the full 23-file parity set was bumped to `20261023parity1` in the P1 restore below.)

## P1. Post-rebase restore (Chunk 3, ADAPTED onto the new base)

- `84ccb03e` ← `d332e859` test: re-aim source guards at the restructured stream paths (post-rebase)
- `6a01e352` ← `38c86045` fix(post-rebase): restore branch-specific behavior on the upstream rebuild (ADAPTED — models.py empty-turn keep, search _call_provider seam, agent_loop route_tools-None guard, 23-file buster parity → `20261023parity1`, dead-code drop, test re-aims)

## P3. Completion streaming (Chunk 3)

- `cda4db89` ← `f738b263` feat(completion): opt-out live answer streaming (ODYSSEUS_LIVE_ANSWER_STREAM)
- `c5914a15` ← `15542d9f` feat(completion): ODYSSEUS_COMPLETION_GATE=0 bypasses the whole gate (replaces non-functional LIVE_ANSWER_STREAM flag; per-request read, upstream default unchanged)
- `f27ca5c6` ← `9164b030` fix(completion): bypass rewrite keeps terminal bubble = streamed prose (transcript wall fix)

ABANDON (5, superseded within Scaffold — never ported): `2236c70e 95422d48 2908e02c d259efc3 ca3fda9e` (net-zero E2E diagnostic + its reverts; fixes re-landed as 2e3ba498 / 934b8366+8184bebf, which ARE ported above).

## Dev-only (no Scaffold origin)

- `ab46aa94` docs(specs): ROADMAP moved to ImprovementsDev as the live port tracker (chunk 1 in progress)
- `f3b1aea2` test: re-aim 3 source-pinned harnesses at the post-security base (chunk 1 RE-VERIFY; behavior unchanged)
- `9bd70302` docs: chunk 1 complete on ImprovementsDev (346/346 gate green) + ROADMAP tracker + guide filename fix
- `ae2b6030` docs(specs): P4 backfill — ImprovementsDev commit-map (post-port SHAs) + ROADMAP chunk-2-complete status
- `add86ba3` — fix(search): drop time_range before reporting empty — silent zero-row engines (post-smoke, dev-only; SearXNG time-range-agnostic engines return 0 rows)
- `4532de56` — fix(voice): resume AudioContext on the mic-permission gesture path (post-smoke, dev-only; first-click-dead mic fix)
- `ae12d8f7` — chore(static): bump voiceMode.js buster → 20261022micresume1 (cache invalidation for the voice fix)
- `0a9dc2e0` docs(specs): ROADMAP + commit-map — post-smoke search/voice fixes (add86ba3, 4532de56, ae12d8f7)
- `3ee615e7` docs(specs): ROADMAP — upstream/dev rewritten (7 behind incl. incident-CA TLS series); deploy safe (update.sh no-rebase)
- `d722639f` — test(authority): scrub ODYSSEUS_COMPLETION_GATE in test_agent_runtime_context (hermetic; host env leaked the fork flag into upstream-pinned disclosure assertions — same class as bd3947cd)
- `7cb56aa6` — docs(specs): commit-map + ROADMAP — Chunk 3 complete (strict 7 + P1 2 + P3 3 code + hermetic scrub; 1609 green)
- `a85f09b0` — docs(specs): commit-map — backfill 3 unmapped docs commits (ae2b6030, 0a9dc2e0, 3ee615e7) to restore the ahead=entries+1 invariant
- `043a686e` — fix(agent): blocked preemptive explicit tool call no longer becomes the reply (Backlog #8)
- `d989636d` — feat(browser): ticked Browser button owns the raw Playwright MCP surface (Backlog #9)
- `03e0a612` — docs(specs): ROADMAP #8/#9 fixed status + commit-map backfill (4 rows: 7cb56aa6, a85f09b0, 043a686e, d989636d)
- `9f20f505` — feat(browser): execution-side raw-MCP opt-in reuses ODYSSEUS_EXPOSE_RAW_BROWSER_MCP (Backlog #9; aligns the two opt-in vars to one)
- `874ef867` — docs(specs): commit-map — 9f20f505 (execution-side opt-in var alignment)
- `94edfa88` — fix(agent): preemptive calendar lookup blocked by an execution gate defers to the model round (Backlog #8; same leak, second branch)
- `23351ef4` — docs(specs): ROADMAP #8/#9 COMPLETE status (calendar tail 94edfa88, env alignment 9f20f505) + commit-map rows
- `20cd9b41` — docs(specs): commit-map — backfill 3 unmapped docs commits (03e0a612, 874ef867, 23351ef4) + fix tail ordering; restores ahead=entries+1
- `f6f38fea` — docs(specs): ROADMAP #9 — correct superseded 'no native private_browser' claim (real native tool, metadata-only in local mode)
- `46272616` — fix(agent): scope completion-gate bypass terminal rewrite to the final round's prose (Backlog #10; final-bubble transcript wall on long agent turns)
- `ec015031` — docs(specs): commit-map — backfill 20cd9b41 + f6f38fea rows (restores ahead=entries+1)
- `a1fec8c2` — docs(specs): ROADMAP #10 FIXED status (46272616) + commit-map row
- `91a8f71c` — docs(specs): commit-map — backfill ec015031 + a1fec8c2 rows (audit; restores ahead=entries+1)
- `98e7707c` — docs(specs): ROADMAP — smoke verified 2026-10-28 (user confirmed #10 works post-restart; #8/#9 live); status updated per keep-current
- `2c535b47` — docs(specs): ROADMAP — Backlog #11 logged (deleted user messages still reach live session agent context) + status line
- `057f4d2e` — docs(specs): commit-map — backfill 91a8f71c, 98e7707c, 2c535b47 rows (audit keep-current; restores ahead=entries+1)
- `1c23ba38` — docs(specs): ROADMAP — Backlog #12 logged (final answer routed to thinking field) + status line + commit-map row (057f4d2e)
- `afdf2b56` — docs(specs): commit-map — 1c23ba38 row (Backlog #12)
- `d8b67c01` — test(chat): repro guard — deleted stamped message leaves live context (Backlog #11 verification)
- `16cb3e22` — docs(specs): ROADMAP — Backlog #11 CLOSED as misdiagnosed (app.log resurfacing, not context leak) + commit-map row (d8b67c01)
- `f77550fd` — docs(specs): commit-map — backfill afdf2b56, d8b67c01, 16cb3e22 rows (Backlog #11 closure; restores ahead=entries+1)
- `4f91907d` — docs(specs): ROADMAP — status line: #11 CLOSED as misdiagnosed (2026-10-29)
- `df1a71cb` — docs(specs): commit-map — f77550fd + 4f91907d rows (restores ahead=entries+1)
- `ff754834` — docs(specs): commit-map — df1a71cb row (restores ahead=entries+1)
- `444608f5` — docs(specs): ROADMAP — session log: #11 closure evidence + sandbox push workaround (verified)
- `a9254ae6` — docs(specs): commit-map — ff754834 row
- `2ca1e255` — chore(deploy): update.sh pinned to ImprovementsDev so the port branch is self-updating via deploy.sh
- `fc3f14cb` — docs(specs): PORT-GUIDE — post-security port plan (Scaffold -> ImprovementsDev)
- `80c2d98a` — docs(specs): PORT-GUIDE — post-security port plan (Scaffold -> ImprovementsDev)
- `f786bcdf` — docs(specs): PORT-GUIDE — §F dual-version deploy state (2026-10-21)
- `12c8d1b9` — docs(specs): commit-map — backfill 444608f5 + a9254ae6 rows (restores ahead=entries+1)
- `d08d3acf` — fix(agent): strip visible-prose echoes from persisted thinking field
- `9d772ccc` — docs(specs): ROADMAP — Backlog #12 partial resolution (echo sub-variant d08d3acf) + commit-map backfill 6 rows (restores ahead=entries+1)
- `f38fae45` — fix(agent): persist the final round's answer, not the full transcript, on reload (Backlog #12)
- `031284fe` — fix(sse): idle-stop for wedged turns in _sse_keepalive (Backlog #13 silent-stall)
- `64f1088d` — docs(specs): ROADMAP — #13 silent-stall sub-variant FIXED (max_idle idle-stop, 031284fe) + status line
- `4dae1618` — docs(specs): commit-map — backfill 9d772ccc + f38fae45 + 031284fe rows (restores ahead=entries+1)
- `f6522971` — docs(specs): commit-map — backfill 64f1088d row (missed in prior pass)
- `f48e92b7` — docs(specs): ROADMAP — #12 transcript-wall sub-variant CONFIRMED RESOLVED by user
- `eb5e35a6` — docs(specs): ROADMAP — chunk-3 NEXT items done (deploy + smoke 2026-11-01); #2 strict sub-check ticked; hold period started on ImprovementsDev @ 61136711
- `17db90d6` — docs(specs): commit-map — backfill 4dae1618 + f6522971 rows (self-row omitted by keep-current rule; restores ahead=entries+1)
- `61136711` — docs(specs): commit-map — backfill f48e92b7 row (restores keep-current: only HEAD unlisted)
- `704932e9` — docs(specs): ROADMAP — #2 voice smoke PASSED (item #2 CLOSED: bash+voice+strict all green); commit-map backfill eb5e35a6
- `95a3b0e7` — fix(agent): detect silent terminations at the loop break — no tool call, empty visible content, long reasoning (Backlog #12, 20:11 sub-variant; TDD 5 red→green, full-suite A/B delta = 0)
- `e7b195e8` — docs(specs): ROADMAP #12 silent-termination detection FIXED (95a3b0e7) + status line + commit-map backfill 4 rows (17db90d6, 61136711, 704932e9, 95a3b0e7; self-row omitted by keep-current rule)
- `2d031991` — fix(agent): double-check of 95a3b0e7 — pointer must reach the live client (delta after the marker frame; chat.js skips the warning type), tool_events param renamed final_round_tool_events (Backlog #12; focused net 76 passed)
- `51634960` — docs(specs): ROADMAP — #12 double-check + fix 2d031991 (live-bubble pointer via delta) + commit-map backfill e7b195e8
- `a9cc0abe` — docs(specs): commit-map — backfill 2d031991 row (self-row omitted by keep-current rule)
- `a80a2d37` — docs(specs): commit-map — backfill 51634960 row (self-row omitted by keep-current rule)
- `e523d1b4` — docs(specs): commit-map — backfill a9cc0abe + a80a2d37 rows (restores keep-current: only HEAD unlisted) (self-row missed; backfilled here)
- `5a041cba` — fix(agent): silent-termination guard measures the inline think channel (Qwen path) + persists hidden raw text before the pointer (Backlog #12; TDD 7/7, focused net 140 passed)
- `5153c22a` — docs(specs): ROADMAP — #12 third pass: inline think channel (Qwen) at 5a041cba + status + #12 entry + commit-map row
- `49fd3959` — fix(agent): silent-termination persistence idempotent per surface — standard path keeps the think markup (strip_tool_blocks preserves it), so the 5a041cba raw re-append duplicated it; extracted silent_termination_persistence() with per-surface endswith check + real tool_blocks at call site (Backlog #12 fourth pass; TDD 10/10, focused net 143 passed)
- `9c8f4eff` — docs(specs): ROADMAP — #12 fourth pass: idempotent persistence (49fd3959) + status + #12 entry + commit-map row
- `9f85434a` — docs(specs): commit-map — backfill 5153c22a row (keep-current: only HEAD unlisted)
- `08792a25` — docs(specs): commit-map — backfill 9c8f4eff row (keep-current: only HEAD unlisted)
- `23dc007e` — docs(specs): commit-map — backfill 9f85434a row (keep-current: only HEAD unlisted)
- `748902eb` — docs(specs): commit-map — backfill 08792a25 row (terminal: only HEAD unlisted)
- `01809b70` — docs(specs): commit-map — backfill 23dc007e row (keep-current: only HEAD unlisted)
- `dc716038` — docs(specs): commit-map — backfill row
- `4673448d` — docs(specs): commit-map — backfill row
- `daba75a3` — docs(specs): commit-map — batch-backfill remaining rows (keep-current: only HEAD unlisted)
- `3a78f07f` — docs(specs): ROADMAP — Backlog #14 logged (full-branch code review, 5-commit batches B01–B37)
- `a17915c8` — fix(ui): resolve #session-<id> deep links (agent link convention was never stripped; Backlog #15, TDD 5/5, node --check clean)
- `2eda1c28` — docs(specs): ROADMAP #15 entry + status + commit-map backfill (daba75a3, 3a78f07f, a17915c8; keep-current restored)
- `a374a5da` — docs(specs): ROADMAP — #15 second pass (reopened, zero-message deep-link gap) + Backlog #16 logged + commit-map backfill
- `2a3bdb46` — docs(specs): ROADMAP #14 — B01 reviewed 5/5 OK (1/37) + B38 pending note
- `3e740233` — fix(deploy): update.sh — B01 review fixes (F1 ERR-trap service restore, F2 honest exit + FOLLOW=1 tail gate, F3 COMPOSE_F rename)
- `b92206aa` — docs(specs): ROADMAP #14 — B01 finding: merge-base precision fix + second-pass findings F1–F5 (fixes in 3e740233)
- `efa75f1b` — docs(specs): ROADMAP #14 — B02 reviewed 5/5 OK (2/37)
- `24d17b39` — docs(specs): ROADMAP #14 — B02 finding precision: 58e5ada5 also adds new 'moonshot-v1' key (re-review)
- `dcc828b7` — docs(specs): ROADMAP #14 — B03 reviewed: 4 OK, 1 latent issue (99614580 undeclared _lastTargetHeight, fixed by B04 918d9e94)
- `0fdab570` — docs(specs): ROADMAP #14 — B04 reviewed 4 OK + 1 issue (setup.sh readiness probe list unsatisfiable on fresh installs; survives to HEAD) (4/37, 20/181)
- `5f971166` — docs(specs): ROADMAP #14 — B05 reviewed 5 OK + 2 info (5/37, 25/181)
- `0586b044` — docs(specs): ROADMAP #14 — B06 reviewed 5/5 OK + 2 info (6/37, 30/181)
- `c5992213` — docs(specs): ROADMAP #14 — B07 reviewed 5 OK + 3 info (7/37, 35/181)
- `59ee7fc4` — docs(specs): ROADMAP #14 — B08 reviewed 5 OK + 2 info + 1 docs issue (#14-B08) (8/37, 40/181)
- `1d5b4919` — docs(specs): ROADMAP #14 — B09 (5 OK + 3 info + 1 transient #14-B09, self-fixed in-batch) + B10 (5 OK + 4 info, no open issues) reviewed (10/37, 50/181)
- `bb36f8cc` — docs(specs): ROADMAP #14 — B09 finding precision: compare-strip line ref 3533 (not 3540–3545, which is the broader _compare_strip set) (re-review)
- `6aa1c3e4` — docs(specs): ROADMAP #14 — B10 re-verification loop: note's latent edge retracted (false positive), all claims hold
- `703ebfce` — docs(specs): commit-map — backfill 14 rows a374a5da→bb36f8cc (restores keep-current)
- `10b8e225` — docs(specs): ROADMAP #14 — B10 second re-verification round: 2 new pre-existing findings (#14-B10a queued-bubble host breaks deleteMessage flat sweep, #14-B10b mid-stream delete sweeps un-stamped holder)
- `62d6aa0d` — docs(specs): ROADMAP #14 — B11 reviewed: 4 OK + 1 real defect (VAD streaming utterance audio spliced — fixed in-range by B13 3f57578f) (11/37, 55/181)
- `53dcb9b0` — docs(specs): ROADMAP #14 — B12 reviewed: 4 OK + 1 real defect (353d0e3e shipped an unparseable chat.js; self-healed by be45b649) (12/37, 60/181)
- `aca7c0b4` — docs(specs): ROADMAP #14 — B13 reviewed: 4 OK + 1 real defect (the batch's own headline — 3f57578f fixes B11's splice defect, empirically proven at every SHA) (13/37, 65/181)
- `2f8ff507` — docs(specs): ROADMAP — Backlog #17 LOGGED + root-caused (final-bubble fence loss on local-model agent turns; repro row f139ebc2, fix pending TDD)
- `04ac2f2d` — fix(history): order pages by (timestamp, id) so OFFSET pagination tiles the transcript (dev-only, pager review — /api/history paginated branch sorted on the tie-prone DateTime alone, so OFFSET pages could duplicate/skip same-second rows; TDD red→green with a page-tiling regression test; focused net 67 passed)
- `fd7a798d` — fix(ui): measure pager height delta after the page resolves, before rendering (dev-only, pager review — pre-fetch height baseline credited stream frames to the prepend, viewport jumped on page load; new node harness 5/5, mutation matrix: both known-bad placements red, fixed placement only green)
- `57213bf8` — docs(specs): ROADMAP — pager review → 2 dev-only fixes (04ac2f2d + fd7a798d) + commit-map rows
- `57a7748c` — docs(specs): ROADMAP — Backlog #18 LOGGED (loop-breaker guard text routes to the user instead of the agent; user directive 2026-11-24: guard nudge → agent context, not a user-facing bubble; seams at agent_loop.py ~31824-31862 + chat.js loop_breaker_triggered rendering)
- `52a59c3e` — docs(specs): commit-map — backfill 57a7748c (Backlog #18 loop-breaker nudge entry)
- `99730e0e` — feat(searxng): enable Baidu + Yandex engines (stock + FlareSolverr fallbacks) — settings.yml adds baidu/yandex stock engines (enabled) + baidufs/yandexfs FlareSolverr fallbacks (disabled by default) for 百度安全验证/SmartCaptcha challenges; flaresolverr_engines.py adds yandex+baidu result-parser site configs, prefers the anchor `mu` attr (real destination) over redirect href for Baidu. (dev-only; user-requested search-engine expansion)
- `f2623991` — fix(update): stay on the checked-out branch instead of resetting to ImprovementsDev (deploy.sh 2026-11-25 — update.sh no longer force-resets the prod worktree to the port branch on `deploy.sh [Improvements]`, so `Improvements` and `ImprovementsDev` can diverge as separate deploy targets; this commit is HEAD on both branches)
- `0d521d30` — fix(security): stop the agent from re-enabling tools an admin disabled (#6357) (clean cherry-pick of upstream 57a1859f; disabled_tools is now a one-way ratchet — enable_tool refused + dropped from schema/prompt/index, disable_tool/list_tools intact; tool-group ceiling verified untouched; 322-test focused net green)
- `d1afdb3c` — fix(chat): show the timeout message instead of an empty bubble (#6764) (intent-port of upstream ae03bb83 onto fork-modified chat.js: _isAgent hoisted to catch-visible scope at :2338, try-scoped const became plain assignment; upstream static guard test ported verbatim, 1/1 green; node --check clean)
- `ad04d33d` — fix(chat): harden stream-watchdog idle/status handling across server contracts (intent-port of upstream 871c0c06 + 76ab7241 — siblings, former subsumes latter; accepts both our 404 and upstream's 200-idle contracts; fork reattach-via-resume + first-token prefill guard preserved; no prose buffering reintroduced)
- `f9fe0929` — fix(chat): stream-watchdog — treat a malformed 200 as non-idle (pick-3 refinement caught on self-review: unparseable 200 body is not proof of idleness — conservative no-op instead of reattach, exact upstream 871c0c06 semantics)
- `b7199aaa` — feat(agent): expose chat history with existing chat scope (#6443) (clean cherry-pick of upstream b4ae7ebc; port step 2, pick 1/10)
- `4184e933` — chore: harden and update supporting services (#6788) (clean cherry-pick of upstream a0c93f38; docker-compose hardening)
- `fd47a868` — chore(compose): parameterize searxng host port via SEARXNG_HOST_PORT (#6598) (clean cherry-pick of upstream 12b9c5f2)
- `969138b0` — fix(compose): default ODYSSEUS_TTS_CACHE_MAX_BYTES so compose stops warning (#6619) (#6645) (clean cherry-pick of upstream dc0fbbf7)
- `c8d77565` — fix(docker): forward ODYSSEUS_FIRST_TOKEN_TIMEOUT through compose (#6778) (clean cherry-pick of upstream 285d05e7)
- `a65cf5b2` — feat(search): add You.com as a search provider (keyless, optional key) (#6809) (clean cherry-pick of upstream cf0aa71d; applied clean despite both forks touching search files — hunks did not collide)
- `bd298a88` — feat(api): self-serve API token management in Settings → Account (#5750) (clean cherry-pick of upstream f4d7e4ea)
- `cfdde183` — feat(admin): rename model endpoints inline (#6970) (intent-port of upstream 8450793f; one known conflict in tests/test_cookbook_endpoint_registration.py resolved with the upstream hunk; its serve-session-dependent tests later gated in e6d23a2d)
- `7367f6e2` — feat(settings): per-endpoint native tool-calling toggle in Added Models (#6545) (intent-port of upstream 25e3e410; one known insertion conflict in static/js/admin.js — fork code kept, toggle block inserted, upstream's initModelCustomization() call dropped: it belongs to the deferred per-model cluster and is absent from our tree)
- `6d123671` — feat(settings): add foreground fallback controls (#5812) (intent-port of upstream e195177f; executor stalled mid-resolution — sw.js version-constant conflict resolved by Kimi: fork CACHE_NAME scheme kept, bumped v660-foreground-fallback, upstream precache addition adopted; 195 pick tests green)
- `b35d521e` — fix(agent): consecutive-failure breaker trips on blind retries, not adaptation (was: ANY 2 consecutive all-failed rounds forced a final answer — killed a 64-round autonomous run on 2 unrelated command mistakes; now: hard force at the configured limit only when the SAME exact call fails again; distinct consecutive failures tolerated to 2x the limit; artifact-repair path unchanged; 2 regression tests)
- `e6d23a2d` — test(port): gate upstream-added tests on unported dependencies (step-2 audit: 18 tests from 8450793f need the unported serve-session feature #6969/6f2b58c8 — documented skip markers; supports_tools browser-harness test skipif'd on node_modules/playwright presence)
- `00962c70` — fix: refresh outbound HTTPS trust and installer bootstrap (clean pick of upstream df1c2c8b; port step 3a)
- `77e1ff6d` — fix(tls): accept hashed non-CA certificates during trust checks (clean pick of upstream c4fdaf59; step 3a)
- `b6e561e4` — fix: distrust incident certificates in Chromium and gRPC (clean pick of upstream 5d0a219e; step 3a)
- `f7ef2b31` — fix(security): detect incident CAs in custom trust stores (clean pick of upstream cd9f1f73; step 3a)
- `f2123187` — fix(security): verify deployed trust before dependency work (clean pick of upstream 77a02c30; step 3a)
- `a861614e` — fix(security): refresh client trust and adopt corrected upstream SearXNG (#6791) (clean pick of upstream ed78beee; step 3a)
- `15180e01` — chore(approvals): name the drifting field on exact-approval claim mismatch (diagnostic instrumentation: per-field fingerprint logs at seal + on claim mismatch, with a sealed-record reconstruction check; kept — it pinpointed the cb171e38 bug in one live reproduction)
- `cb171e38` — fix(approvals): make continuation-query normalization idempotent at the truncation boundary (strip()[:4000] re-applied at claim changed >4000-char queries truncated at a whitespace char, so the sealed digest could never match and every long-brief approval was rejected with "did not match this tool request"; strip after truncating too; 2 regression tests; prod cherry-pick d5fecfa0)
- `1eb37cf2` — feat(llm): apply per-model generation settings at call time (pick of upstream 4f6681fa; UU routes/chat_routes.py hand-merged — resolve_temperature import kept, unused _shutdown import dropped (verified 0 refs), all 3 temperature call sites match upstream intent; DU src/editor_agent_model.py adopted as theirs — 736-line upstream module, inert: nothing in our tree imports it)
- `ca602cd1` — feat(llm): widen per-model settings entry and context budget (pick of upstream 0f5a0a40; 4 upstream test files taken theirs; src/model_customization.py UU from intermediate upstream 3ca47bed resolved theirs — verified byte-identical to upstream 0f5a0a40; thinking-toggle clamp deletions auto-merged)
- `f45990f2` — feat(settings): show effective model settings in the panel and popups (pick of upstream bcb0d8d2; UU static/index.html card block taken upstream; DU static/js/settings/modelCustomization.js (defines initModelCustomization) + panel_js test taken theirs)
- `2bb919d1` — feat(settings): add per-model settings box to Added Models (pick of upstream 7c2ab34c; upstream two-chain history caused 3 conflicts — index.html + modelCustomization.js kept at pick-3 state (verified byte-identical to upstream merge 05fe5b23), admin.js kept both sides in upstream order; initModelCustomization import+call verified exactly-once — step-2's deliberately dropped call re-introduced)
- `f351c605` — feat(mcp): let a deployment declare local MCP tools (#6330) (pick of upstream 6fced412; 3 hand-merges: authority.py 2 regions — all 96 upstream added lines verified present, fork tool-group/CORE_TOOL_GRANTS blocks intact; generate_env_reference.py + configuration-reference.md — fork entries kept, 2 new ODYSSEUS_LOCAL_MCP_* vars added. Unset vars keep pre-port behavior; declared read tools classify READ_PRIVATE/EXTERNAL_UNTRUSTED per the commit's second bullet — the taint gate is preserved by design, the narrowly scoped same-server write continuation is what removes the repeated approvals)
- `6e57191a` — fix(settings): enforce per-model generation safeguards (clean pick of upstream e67664c3; follow-up to the step-3b cluster)
- `05ee95c8` — test(port): gate nonstreaming thinking-guard test on unported collection DB (e67664c3's test posts /api/chat unpatched; upstream's same-commit conftest moved the collection DATABASE_URL to a file-backed collection.db for TestClient thread hand-off under SingletonThreadPool — our conftest still :memory:. Documented skip, body untouched; re-enable when the conftest change is ported)
- `a8f152ee` — fix(prefs): serialize preference updates and eliminate concurrent lost writes (intent-port of upstream 9fdeb64a's prefs nugget; _update_for_user/_mutate_for_user store_transaction read-merge-write with null-removes-key + fork foreground-policy root-slot convention, off-loop worker-thread wrappers, _save_for_user decorated, PUT through the transaction + new multi-key PATCH /api/prefs (400 guards, 32-key cap, caller-scoped); core/atomic_io.py thread-local _STORE_ACTIVE_PATHS re-entrancy guard (flock is not re-entrant across fds; nested locked saves inside an outer transaction); generic _mutate_for_user primitive kept for nugget 2; 7 new concurrency tests + existing suites green)
- `9079492c` — docs(specs): ROADMAP — step-3d decision: 9fdeb64a declined wholesale, 3 correctness nuggets queued for intent-port (backfill)
- `d0605a5a` — docs(specs): ROADMAP — step-3d nugget 1 complete (a8f152ee, audited); context-churn loop post-mortem + split-brief strategy (backfill)
- `c71ac81a` — fix(backup,caldav): stop restores and account saves reverting concurrent preference writes (intent-port of upstream 9fdeb64a's second correctness nugget; backup restore uses locked partial updates with null-removes-key, CalDAV account mutations and legacy migration are serialized inside preference transactions off-loop, task onboarding writes only its own keys atomically; saved-account test_connection await completed with network probe kept outside the lock; 6 deterministic race/regression tests + 301 related + 338 task tests green; completed and audited by Kimi after Qwen's partial run)
- `0f839491` — docs(specs): commit-map — backfill e523d1b4 (self-row miss) + aca7c0b4 + 2f8ff507 + 57213bf8 rows (keep-current: only HEAD unlisted)
- `a0a4d0e2` — docs(specs): ROADMAP — 11-25 redeploy entry fact-checked (cleanup attribution, deleted dated branches→tags, deploy.sh guard fix) + update.sh reset-bug mechanics; commit-map backfill 52a59c3e
- `0338f29f` — docs(specs): ROADMAP — port step 1 complete (3 picks, 4 commits, audited) + Backlog #18 live confirmation + stream-then-final observation; commit-map rows 0d521d30/d1afdb3c/ad04d33d/f9fe0929
- `3a82f68e` — docs(specs): ROADMAP — port step 2 complete (10 picks, audited) + Backlog #19 (notes-parser hijack) + breaker fix b35d521e; commit-map rows for all 12 commits
- `47840382` — docs(specs): ROADMAP — port step 3a complete (6 picks) + exact-approval fix cb171e38 live-verified; commit-map rows for all 8 commits
- `373f52fe` — docs(specs): ROADMAP — port step 3b complete (4 picks, audited) + commit-map rows; flag e67664c3 safeguard follow-up
- `702bb872` — docs(specs): ROADMAP — port step 3c complete (2 picks + gate, audited) + commit-map rows; conftest collection-DB change queued
- `9779d766` — docs(specs): ROADMAP — step-3d nugget 2 complete (c71ac81a, audited); commit-map backfill
- `ff624eb6` — fix(agent): scope routing intent to request clauses (routing signals now scope to individual request clauses — multiline coding briefs no longer combine unrelated words from separate sections into unintended external lookups or mailbox operations; positive controls for genuine same-clause requests remain covered; 2 new tests in tests/test_turn_contract.py; dev-only, not pushed or deployed)
- `4f433e5a` — fix(settings): report manage capability and gate admin data on settled auth status (ported from upstream 9fdeb64a) (step-3d N3a: GET /api/auth/status reports auth_enabled + can_manage_settings; shared settled auth-status loader gates privileged admin data without changing is_admin or privileges; 4 new Python tests + 3 new Node tests, 259 existing auth/admin tests passed; 3 unrelated Playwright runs unavailable — playwright package absent — not recorded as regressions; dev-only)
- `ec497ae4` — fix(settings): defer privileged initialization until access settles (ported from upstream 9fdeb64a) (step-3d N3b: settings access settles before privileged initialization; coordinator shares in-flight initialization, retries after failure without timers, guards endpoint refreshes; 7 Node tests + 5 new wiring tests + 13 adjacent module/UI tests passed; dev-only)
- `67c1d67b` — fix(cache): fence stale list refreshes after owner mutations (ports the applicable cache-fencing semantics of upstream 0133de6f: a delayed mailbox read cannot restore old response-cache entries or index flags after a successful owner mutation; manual refresh still permits its own cache write; 2 deterministic race tests + 96 adjacent mailbox tests passed; completed by Kimi after Qwen stalled with partial edits; dev-only)
- `51d8cba9` — fix(tests): keep collection schema visible across client threads (completes the queued collection-DB fixture port: actual fixture source is upstream 2e35f366 plus the path-assertion correction in 2f408858 — e67664c3 carried the affected test but did not change conftest.py; the collection database now uses a runtime-owned file, engine disposal precedes runtime removal, and the 05ee95c8-gated nonstreaming thinking-mode test is re-enabled without changing its body; 8 thinking-compatibility tests with zero skips + 9 database/runtime + 144 model-customization + 312 chat/authority/tool-policy tests passed; dev-only, not pushed or deployed)
- `65f16ec2` — fix(auth): revoke API tokens when an admin is demoted (#6831) (#6832) (clean `-x` pick of upstream c21980f5; demotion purges the owner's API tokens and invalidates the token cache on every demotion attempt; 13 focused token/user tests + 52 token-route/gate/capability tests passed; three adjacent failures were a fixture-stub omission repaired by 011f6db8, not a production import defect)
- `011f6db8` — fix(tests): complete endpoint resolver auth regression stub (focused fixture repair: adds the missing resolve_owner_registered_endpoint_url stub expected by task-route imports; 15 auth-regression/lock tests + 41 auth-policy/regression/concurrency tests passed)
- `6c56b63e` — fix(auth): validate privilege value types and reject non-object bodies (#6829) (#6830) (clean `-x` pick of upstream 9974841c; 26 privilege-validation/admin tests + 41 policy/regression/concurrency + 52 token-route/gate/capability tests passed)
- `ede98a71` — fix(auth): reject usernames with slashes, control characters or over 64 characters (#6820) (#6821) (clean `-x` pick of upstream 7fdc9788; 55 username/policy/admin + 30 regression/concurrency/privilege + 52 token-route/gate/capability tests passed)
- `fe608ac6` — fix(api): answer 400 for a malformed body on integrations and document export-zip (#6905) (clean `-x` pick of upstream 91922d85; 16 document/export + 54 integration + 52 token-route/gate/capability non-Playwright tests passed; three test_document_module_api.py failures are the established missing-Playwright environment issue, not regressions)
- `04a8d327` — fix(email): decode MIME alternatives without duplicating bodies (#6953) (clean `-x` pick of upstream 682662d3; shared MIME decoding handles alternatives and unknown charsets without duplicate bodies; 24 new decoding + 24 MCP mailbox + 19 adjacent mailbox tests passed)
- `821d62bd` — fix(email): classify MIME parts by parsed disposition (#7226) (clean `-x` pick of upstream 052bd417; 81 MIME-disposition/decoding + 24 MCP mailbox + 19 adjacent mailbox + 53 cache/owner-scope tests passed)
- `295d7376` — fix(documents): snapshot confirmed bulk delete identities (#7224) (clean `-x` pick of upstream 4bd1660d; 12 new snapshot + 6 document + 6 frontend-module tests passed)
- `01963719` — fix(calendar): retain UTC provenance in fallback date parsing (#7222) (clean `-x` pick of upstream 3f586a4d; 24 fallback-timezone + 93 calendar regression tests passed)
- `d1ec6578` — fix(email): retain the reader after rejected Spam moves (#7219) (clean `-x` pick of upstream da10c8ee; 7 move-menu result + 46 reader/action-menu/frontend-module tests passed)
- `c0755cdf` — fix(searxng): preserve retained engine selections during migration (#7200) (clean `-x` pick of upstream 89378c4f; 49 settings-migration + 20 adjacent SearXNG tests passed)
- `af593157` — fix(backup): merge saved templates on restore instead of replacing them (#6940) (clean `-x` pick of upstream 6e47bfd2; user templates and group presets merge by ID with validation; 25 import-merge + 34 backup/prefs/atomic + 20 backup/preset tests passed)
- `119fe2a3` — fix(runtime): recognise Podman containers so host.docker.internal is not rewritten (#6673) (#6708) (clean `-x` pick of upstream 9ff572c7; shared runtime helper recognizes Podman markers and endpoint resolution delegates to it; 8 container-detection + 42 endpoint-resolver + 128 Docker/provider/shell tests passed; stable patch ID matches upstream)
- `0d0e7fb8` — docs(specs): close out upstream fix batch through Podman detection (ROADMAP closeout for 13 accepted commits after e35053d7; commit-map backfilled oldest→newest with exact subjects, upstream attribution, verified gates, and deferral reasons; completed by Kimi after Qwen repeated its preliminary report; validation confirmed every commit through 119fe2a3 mapped, no conflict markers, clean diff)
- `a5c88bef` — docs(specs): establish upstream convergence contract (governing policy for ImprovementsDev per owner directive 2026-11-29)
- `476d8ee2` — fix(cookbook): recover from stale llama-server shims (dev-only)
- `8ff26040` — fix(tests): provide admin app context for shim runner regression (dev-only)
- `a4ffa550` — fix(tools): add the native function schema for generate_image (dev-only)
- `5c927e48` — fix(agent): make preview and browser output parsers linear (#7003) (dev-only)
- `b938b023` — test(cookbook): adopt HF GGUF file route regression coverage (upstream 9a1fdb19 regression file; production repo→repo_id fix already present in 2ceb4824; 3+3 tests green)
- `cb1795f0` — docs(specs): retire rebase-era workflow guidance
- `ef853cff` — docs(specs): add audited upstream update driver (UPSTREAM-CONVERGENCE §6.1 automatic chunk/audit protocol)
- `0504af1c` — docs(specs): clarify update chunk commit flow
- `8acd368b` — fix(agent): don't clamp an unknown context window to the small-server budget (#6678) (#6706) (clean `-x` pick of upstream a1a7f8fc, queue C5; clamp now applies only to a known context window; 2 new budget tests + 107 adjacent agent-context/loop tests passed; import, diff --check, status clean; AWAITING-AUDIT)
- `6cc346e0` — docs(specs): record C5 execution result and AWAITING-AUDIT state (ROADMAP: queue C5 → AWAITING-AUDIT with result `8acd368b`, pinned upstream/dev `d88c0a52`, C5 execution result appended; commit-map backfilled the 10 unlisted commits oldest→newest)
- `12b01c6f` — docs(specs): correct C5 result SHA to verified implementation SHA (ROADMAP: invalid mixed prefix/suffix `8acd368b9b418f1af547f65fe8de2046e13a57eb` replaced with the verified `8acd368bd03ec81482b7d3cab597d5d44eabc970`; single-line change, 6cc346e0 not amended)
- `b19956ad` — fix(pdf): import unchecked form checkboxes as unchecked (#7175) (clean `-x` pick of upstream d88c0a52, queue C6; both changed blobs git-identical to upstream blobs; core unchecked-checkbox regression test passes; 1 environmental failure `test_choice_group_keeps_selection_on_a_later_widget` — PyMuPDF 1.27.2.3 reports a fresh widget's .xref as 0 right after add_widget, so xref_get_key raises "bad xref"; not a porting defect, no expectations weakened; adjacent `-k "pdf_form and not checkbox_state"` net green; import + diff --check clean; AWAITING-AUDIT)
- `47ac6080` — fix(agent): ignore successful mutations in unchanged-result guard (local fork-side fix, not an upstream pick: the unchanged-result loop guard now skips a round that completed a successful workspace/contract mutation, so distinct successful edits with identical tool-result text no longer trip the breaker; 4 new tests; `test_loop_breaker_runaway.py` 13 passed + new async regression test passed (PROD interpreter); dev-only, in scope for the current audit)
- `526d4d7a` — docs(specs): record C5/C6/47ac6080 audit approval and the C7 ADAPT reconciliation plan (Kimi audit 2026-12-01, no findings: C5 `8acd368b` + C6 `b19956ad` ACCEPTED, `47ac6080` approved; ROADMAP: C5/C6 rows -> ACCEPTED, status line, C7 row counts corrected (13 editor JS files, 3 absent, 7/8 test files absent), C7 execution card = read-only ADAPT plan: verified fork state (guard-first closeEditor already present at galleryEditor.js:7582; no .ge-command-palette; leaner editor snapshot predating upstream 17ff9ea8; task_routes hunks portable, storage_owner_for_request at auth_helpers.py:124), two-commit dependency-ordered execution order with gates, e2e env facts, open review questions with defaults; UPSTREAM-CONVERGENCE §8: 2026-12-01 audit decision; C7 stays BLOCKED on plan review; all referenced SHAs verified from live git output)
- `3cfc73ef` — docs(specs): clarify external audit and missing handoffs (define the external auditor as independent of the executing Qwen session and Odysseus host; prohibit session-search reconstruction of missing handoffs; require the owner to supply exact missing instructions, corrections, or audit results; replace pending operational owner/Kimi wording with owner/external-auditor review while preserving historical audit attribution)
- `a998e5a1` — docs(specs): approve corrected C7 execution plan (C7 queue and execution card BLOCKED -> READY after owner approval of the external-auditor-reviewed plan; records all four mandatory corrections: pen-cancel below refusal guard, adaptation of every absent E2E feature, locked npm-ci/browser/Python environment, and fork-wide listener/observer classification; resolves the stale fully-guard-first claim; two implementation commits then AWAITING-AUDIT; no C7 code changed)
- `d55550af` — fix(tasks): log toasts for the local owner when auth is disabled (C7 first ADAPT commit from upstream `1a7fbc4f`; notification-log GET/POST resolve the reserved local owner through `storage_owner_for_request`; final C7 targeted editor/toast-owner gate: 23 passed)
- `9bfcd2e8` — fix(agent): include tool schemas in auto-compaction budgeting (local fork-side runtime fix; tool schemas are included in the preflight context estimate so tool-heavy turns compact before overflow; together with `15da0e52`: 246 targeted compaction tests passed)
- `15da0e52` — fix(agent): recover from llama.cpp context overflow errors (local fork-side runtime fix; recognizes llama.cpp context-overflow responses and drives bounded compact-and-continue recovery; together with `9bfcd2e8`: 246 targeted compaction tests passed)
- `e6b123da` — fix(editor): tear down the editor session on close (C7 second ADAPT commit from upstream `1a7fbc4f`; 14 files, 262 insertions/30 deletions; per-session AbortController/signal cleanup with fork customizations preserved, plus fork-specific `static/js/editor/ai-models.js` listener cleanup found by the adapted browser regression; 4/4 Playwright tests, 221 editor/frontend tests, and 23 targeted editor/toast-owner tests passed; JavaScript syntax and `git diff --check` clean; owner-approved and deployed 2026-12-01)
- `10fc8f44` — docs(specs): record C7 acceptance and deployment (ROADMAP: C7 ACCEPTED + DEPLOYED with results `d55550af` + `e6b123da`, validation, deployment health, preserved snapshot, and the then-current PROD/DEV branch state; UPSTREAM-CONVERGENCE §8 recorded the decision; commit-map backfilled oldest→newest)
- `3413382c` — fix(agent): include tool schemas in auto-compaction budgeting (stable `Improvements` clean `-x` backport of `ImprovementsDev` commit `9bfcd2e8`; paired with `8f0310cf`: 275 targeted compaction/recovery/routing tests passed; normal fast-forward push and owner-approved stable deployment)
- `8f0310cf` — fix(agent): recover from llama.cpp context overflow errors (stable `Improvements` clean `-x` backport of `ImprovementsDev` commit `15da0e52`; paired with `3413382c`: 275 targeted compaction/recovery/routing tests passed; PROD deployed on stable `Improvements` at this result, service/UI/model health checks passed; snapshot `data-pre-Improvements-20261201-171118.tar.gz` preserved)
- `350a6100` — docs(specs): approve C8 and record stable compaction backport (restores the recorded normal PROD-stable/DEV-ImprovementsDev layout; prohibits `--ignore-other-worktrees` branch sharing; maps stable backports `3413382c`/`8f0310cf`; C8 owner-approved ADOPT-CLEAN with additive tests integrated into the same new unpushed pick; C9 remains deferred; local documentation commit, not pushed without fresh owner approval)
- `23314423` — feat(theme): add 18 color controls for Markdown & AI model name rendered in chat (#7343) (queue C8; clean verbatim pick of upstream `22f937c5`, base `350a6100`: five-file production patch patch-ID-identical to upstream `e3d3071a`, exact upstream subject + cherry-pick trailer; additive regression tests in the same commit — 19 advanced control→CSS-variable mappings, Markdown var() fallback chains, AI model-name variable in renderer + settings advMap, 18 picker rows + per-picker reset buttons, applyColors override/default-fallback contract, headless-browser applyColors/save/getSaved round-trip; gates: 8 new focused tests + 6 theme/smoke suites + 221-test editor/frontend gate green (1 pre-existing Playwright browser-revision failure, proven at the pre-C8 baseline); node --check + git diff --check clean; **ACCEPTED (self-audit, 2026-12-02)** — self-audit re-verified patch-ID identical to upstream, committed numstat 422 ins/22 del, 18/18 theme+cli suites, exact subject + trailer; residual soft spot: modal-context visual in a booted session; no external audit requested per revised §6.1)
- `554a8965` — fix(agent): retry repetition-guard failures once per round (local fork-side runtime fix, not an upstream pick: a repetition-guard 502 is now retried once in every agent round, not only terminal-completion rounds; the transport buffers the first attempt so its partial output is never emitted before the retry; `src/agent_loop.py` +4/−1 and new `tests/test_agent_degenerate_retry.py` +33; dev-only, not pushed or deployed)
- `76eff2da` — docs(specs): allow self-audited convergence continuation (owner directive 2026-12-02: routine external-audit gates replaced by executor self-audit + automatic continuation per §6.1; §6 "Self-audit is the default acceptance gate — external auditor optional at owner request"; §6.1.2 discharge an existing AWAITING-AUDIT locally via self-audit; §6.1.8 self-audit, checkpoint, and continue to the next actionable chunk without requesting owner/external review; local documentation commit, not pushed)
- `2db9fa49` — fix(gallery): adapt upstream #7429 — editor mount detection, load-failure close, live-edit close guard (queue C10, ADAPT of upstream `e3d13f40` "fix(editor): mounted checks, load-failure close and Edit tab label in the Gallery editor (#7429)"; 3 conflict hunks in `static/js/galleryEditor.js` resolved in scratch worktree `/home/samy/.c8scratch`, all other files clean; fork customizations preserved: SAM `_samAbortController` cancel, `state.editorDocClickHandlers` sweep, `modalManager.unregister` pass, persist-flush ordering, `editorSessionToken` invalidation, fork's own `_cancelSamQuery` single declaration; 7 files, 639 ins/18 del, `test-results/` excluded; gates: browser guard 15/15, focused e2e 11 passed + 1 skipped (multi-document tab strip requires upstream `34d61a61` #7425, not yet adopted) + 1 failed (`core-workflow.spec.js:28` `#ge-layer-tools .ge-true-mask-btn` 90 s timeout — reproduced identically on the clean `8c60b1a3` baseline worktree, pre-existing, not a regression); `node --check` + `git diff --check` clean; **ACCEPTED (self-audit, 2026-12-02)** — self-audit re-verified the committed diff hunk-by-hunk against upstream, `closeEditor({force:true})` bypass of the fork close-refusal guard, committed numstat, and SHA resolution (`2db9fa49e2561dae80504d8d5369d4a787f57d3b` / parent `8c60b1a3b538f04225eafa5ae3617c52639d826b`); upstream `34d61a61` (#7425, 173-file editor refactor) dispositioned DEFER — 55 merge-tree conflicts (48 content + 7 add/add) against the fork's divergent 68-file `static/js/editor/` structure; large architecture-reconciliation ADAPT, its own chunk per §6.1.6, pending an owner-approved execution plan; dev-only, not pushed)
- `bcd6a098` — docs(specs): record C10 acceptance and 34d61a61 disposition (ROADMAP: queue row C10 + C10 execution result with full gate record + updated Status line; UPSTREAM-CONVERGENCE §8 decision log: C10 ACCEPTED (self-audit, 2026-12-02) result `2db9fa49` + upstream `34d61a61` (#7425) DEFERRED with merge-tree conflict evidence; commit-map entry for `2db9fa49` with the full gate record; local documentation commit, not pushed)
- `7b5f67a3` — docs(specs): backfill commit-map for `bcd6a098` (adds the `bcd6a098` entry; local documentation commit, not pushed)
- `34cc6be8` — docs(specs): complete commit-map backfill for C10 (adds the `7b5f67a3` entry, fixes the `bcd6a098` entry SHA, and refreshes the HEAD pointer; local documentation commit, not pushed)
- `334de64e` — docs(specs): final commit-map backfill (adds the `34cc6be8` entry and refreshes the HEAD pointer; C10 documentation closeout complete)
- `3d32acf3` — merge: promote tested upstream convergence (stable `Improvements`: `--no-ff` merge of tested DEV result `334de64e7defdf6c0051cbf938297e8985dd67ab` into stable `be9eb0b707c0d9b8ab2bc00179e633f5a6258cdf`; result tree byte-identical to `334de64e` (`git diff 334de64e 3d32acf3` empty); pushed fast-forward to `touzenesmy/Improvements`; PROD deployed on it and health-checked 2026-12-03 — service active, `/` 302 → `/login` 200, llama.cpp `/v1/models` 200; normal branch allocation restored)
- `79ae2df6` — fix(search): gallery library per-word search with LIKE escaping (#6584) (clean `-x` pick of upstream `04f8546d`, queue D03; per-word gallery library search with LIKE escaping; 5 new + 19 adjacent tests passed)
- `fb09c920` — fix(gallery): validate album rename and image_ids input (#6822) (#6823) (ADAPT of upstream `76061498`, queue D04; one add/add conflict in `gallery_routes.py` resolved to the upstream `_json_object`/`_image_ids` helpers; 23 + 28 tests passed)
- `5dac2089` — chore(gallery): drop unused decode helper imported by the D04 conflict resolution (no call site in the fork; keeps the delta minimal)
- `400a3b24` — fix(skills): refuse renaming a skill onto a name the owner already uses (#6941) (clean `-x` pick of upstream `9835c1a7`, queue D02; 6 new + 304 adjacent tests)
- `e4f384b7` — fix(history): only accept user/assistant string messages on the session message route (#6826) (#6827) (clean `-x` pick of upstream `d47d85d8`, queue D33; 9 new + 12 adjacent tests)
- `a1dd15e9` — fix(tasks): render daily brief calendars in local time (#6926) (clean `-x` pick of upstream `ef3467e8`, queue D08; 7 new + 18 adjacent tests)
- `80e59ba0` — fix(memory): rank identity records with other relevance matches (#6925) (clean `-x` pick of upstream `5d4e8d57`, queue D24; 14 new + 20 adjacent tests)
- `bb665181` — fix(models): resolve configured defaults after automatic fallback (#6949) (clean `-x` pick of upstream `8532f460`, queue D25; 7 new + 15 adjacent tests; `node --check` clean)
- `b50a1d85` — fix(calendar): render multi-day events within their day cells (#6948) (clean `-x` pick of upstream `1c150909`, queue D41; 56 + 64 adjacent tests; `node --check` clean)
- `ac5e619a` — fix(research): typeset math in visual reports with the shared renderer (#6929) (clean `-x` pick of upstream `06c1e71f`, queue D29; 19 non-browser tests; browser harness blocked by the missing `chromium_headless_shell-1234` environment revision)
- `908ce8d4` — fix(stt): make faster-whisper optional and pin av==18.1.0 (#6718) (ADAPT of upstream `8f5f4d14`, queue D64; requirements conflict resolved minimally — fork `Pillow` line kept, `faster-whisper` moved to optional with the `av==18.1.0` pin; 54 STT/whisper tests)
- `28df6ccf` — fix(effects): open the effect journal in binary mode on Windows (#6811) (clean `-x` pick of upstream `1de3c721`, queue D16; 188 effect tests)
- `cdc2edb3` — fix(hwfit): complete CPU probe results and clear remote ports (#6920) (clean `-x` pick of upstream `ed531cfc`, queue D23; 132 hwfit tests)
- `2a4e4540` — fix(cli): multi-word and literal-wildcard search in odysseus-docs (#7007) (clean `-x` pick of upstream `f00ae350`, queue D22; 6 CLI tests)
- `2f2910ca` — fix(models): skip non-chat models when resolving chat defaults (#6907) (clean `-x` pick of upstream `9276db9c`, queue D06; 22 adjacent tests)
- `edc85140` — fix(documents): preserve the selected chat mode on open (#6945) (clean `-x` pick of upstream `cad14f81`, queue D26; 60 adjacent tests; `node --check` clean)
- `cd746525` — fix(skills): restore the source editor from test results (#6931) (clean `-x` pick of upstream `3efbecd5`, queue D30; 21 passed, 6 browser tests blocked by the same missing browser revision)
- `51c39bca` — fix(chat): honor effective RAG policy in context building (#7025) (clean `-x` pick of upstream `2a413814`, queue D17; 77 adjacent tests)
- `b7233390` — fix(research): retain reports after failed deletion (#7043) (clean `-x` pick of upstream `c1f959ae`, queue D21; 6 adjacent tests; `node --check` clean)
- `ef25df72` — fix(documents): preserve read pagination within tool output budget (#6810) (clean `-x` pick of upstream `f8140180`, queue D34; 9 adjacent tests)
- `c59988c0` — fix(agent): sanitize tool message predecessors to prevent provider errors (refs #6314) (#6476) (ADAPT of upstream `34e4666f`, queue D42; `context_compactor.py` conflict merged — upstream's iterative normalizer adopted with the fork's empty-turn filter preserved inside it; upstream's image-history test gated with a documented skip pending unported `444b60d1`; 50 + 110 tests, 1 skip)
- `f565595e` — fix(docker): retry PyPI fetches in realesrgan wheel builder (#6407) (clean `-x` pick of upstream `239f09cb`, queue D01; curl retries replace urllib metadata fetch; `bash -n` clean)
- `382691b3` — fix(cookbook): diagnose vLLM serves on an NVIDIA driver that is too old (#6727) (#6728) (clean `-x` pick of upstream `a797cee0`, queue D05; 23 cookbook/vLLM tests)
- `8a689fa2` — fix(models): honor visible pinned IDs in route selection (#6922) (clean `-x` pick of upstream `72e8520f`, queue D07; 13 new + 19 adjacent tests, 1 pre-existing skip)
- `d9229abf` — fix(tests): read static sources as UTF-8 in the static assertion tests (#6850) (clean `-x` pick of upstream `64b457dc`, queue D09; 31 tests across the 8 touched files)
- `2071e275` — tests: make hardcoded /tmp assertions OS-neutral (#6864) (clean `-x` pick of upstream `6a43cf23`, queue D10; 75 tests)
- `2dc35bba` — fix: recognize Conifer as a known provider endpoint (#6429) (clean `-x` pick of upstream `37454f9d`, queue D40; 113 provider/endpoint tests)
- `b1eb4bf8` — fix(gallery): drop the second scrollbar on the photo detail view (#6597) (ADAPT of upstream `4126bea1`, queue D19; index/sw.js conflicts were buster-only — fork cache scheme kept with `20261203detailscroll1` and CACHE_NAME v662; 11 gallery visual + 24 precache/module tests)
- `e3e88539` — fix(ui): let confirm-dialog buttons grow to fit wrapped labels (#6617) (ADAPT of upstream `596e1421`, queue D27; buster conflicts, `20261203confirmdlg1`; 10 dialog/parity + 58 dialog/modal tests)
- `7545fbea` — fix(ui): keep the confirm dialog's OK button in line with the others (#6782) (ADAPT of upstream `77964b00`, queue D32; buster conflicts, `20261203dlgok1`; 11 + 58 tests)
- `8e5646e7` — fix(static): carry the D32 buster into the app.js chat import (parity repair: index/sw.js were bumped but app.js was left out of the D32 commit; module-identity parity contract restored)
- `27cf9d3c` — fix(chat): export the complete conversation across PDF pages (#6921) (ADAPT of upstream `1e34f938`, queue D28; `sessions.js` conflict merged — upstream's pager-identity guard adopted, fork's post-await height measurement preserved; 1 print-pagination + 4 PDF/pager tests, 5/5 node pager harness after harness repairs)
- `ff46d321` — test(ui): anchor the pager harness slice before the new print-export helper (D28 inserted `prepareHistoryForPrint` between the harness anchors; its top-level `export` broke `new Function`; five pager assertions unchanged)
- `7b8912ba` — test(ui): return an ok response from the pager fetch stub (D28 rejects non-ok responses as the real fetch contract does; the stub omitted `ok`, aborting every page load; no assertion changed — 5/5 green)
- `676d52b3` — fix(modals): keep restored settings and theme windows open (#6924) (ADAPT of upstream `b7ab0a37`, queue D31; sw.js precache conflict resolved to the new `modalVisibility.js` entry only — upstream's `compare/sse.js` is absent in the fork; 5 new + 54 modal/theme/settings tests)
- `3849bdc2` — fix(cookbook): make the Dependencies recipe Run button pass validation (#6725) (#6726) (clean `-x` pick of upstream `631c0560`, queue D35; 89 cookbook-helper tests; 4 `test_cookbook_dependency_completion_regression.py` failures reproduced identically at the chunk base — pre-existing host/environment issue)
- `389e9867` — style(settings): widen the per-model fields (clean `-x` pick of upstream `968526e7`, queue D37; CSS-only 1-line change)
- `5db889b3` — chore(static): bump the shared buster for the D37 per-model field CSS change (`20261203mcflex1`, CACHE_NAME v665; app.js kept in parity; parity + precache tests green)
- `0d4cdc2c` — fix(search): keep reasoning out of web search queries and stop misrouting named targets (#7054) (ADAPT of upstream `e4cc8efa`, queue D39; `chat_helpers.py` keeps the fork's title call shape and adopts `title_effort`/`thinking_mode`; `llm_core.py` keeps the fork's `Optional[float]` temperature signature required by the per-model cluster and gains upstream's `_nonstream_openai_response_text`; 171 new + 373 adjacent + 36 runtime-context tests)
- `4e003ce2` — fix(chat): warn before regenerate, resend or edit deletes later messages; offer fork (#6225) (ADAPT of upstream `53532417`, queue D13; `chat.js` `user_message_saved` conflict merged — fork user-bubble stamp kept, upstream's `_regenKeptUserBubble` fallback added; 29 + 38 tests)
- `bb8244ef` — feat(settings): add a tool approval mode with an explicit off (YOLO) option (#6304) (clean `-x` pick of upstream `f7f6abf8`, queue D18; no conflicts — ask/auto mode wired to the existing approval gate; 32 new + 733 approval/authority tests)
- `66759e4e` — test(scheduler): synchronize cancellation contention checks (#7337) (clean `-x` pick of upstream `d19575c4`, queue D51)
- `f9f30b57` — test(perf): optimize auth configuration concurrency tests (#7345) (clean `-x` pick of upstream `51d48e77`, queue D56)
- `c7200b53` — test(perf): reduce endpoint authority fixture setup overhead (#7357) (clean `-x` pick of upstream `c4c97f16`, queue D59; the three adopted test-suite picks pass 266 tests together)
- `0d9bcf75` — test(perf): optimize CSS computed style snapshot capture (#7355) (clean `-x` pick of upstream `15a73bfe`, queue D61)
- `48fd7642` — Revert "test(perf): optimize CSS computed style snapshot capture (#7355)" (self-audit step: the snapshot baseline check failed after the pick; the same failure was then reproduced at the pre-round commit `3b1dffd8`)
- `515c536a` — Reapply "test(perf): optimize CSS computed style snapshot capture (#7355)" (restores D61 after proving the CSS computed-style baseline drift is a pre-existing fork-baseline divergence, visible only once the matching Playwright browser revision was installed; no history rewrite)
- `21b5985b` — fix(search,notes): port multi-term snippet positioning (upstream `1d251ef8` #6206) and Notes UI sync (upstream `22144050`) (pre-cycle-2 span closeout; context-verbatim port, fork guards preserved in `session_search.py`; 3 Notes JS files byte-identical to upstream post-change blobs `4160e5c1`/`678b0880`/`bb71cb69`; 17 + 28 pytest, 34/34 node suites)
- `26e7aad7` — refactor(editor): adapt upstream #7425 editor decomposition (upstream `34d61a61`, pin `e3d13f40`) (architecture-reconciliation ADAPT, 324 files changed, 55385 ins / 10993 del; 8 files verbatim from upstream; fork customizations preserved: galleryEditor.js C10 pieces, helpers.js retry-loop, tool-rail 64px/10px, sw.js version bumps, gallery_routes.py splice, gallery.js re-lands, ui.js toast, ai_interaction.py ordering, 16 font files, 7-file CSS merge; 3 notes/ui a11y files reverted as out-of-scope; chat-images routing recorded as follow-up; gate 1015 passed / 2 pre-existing failures — `21b5985b` build-sync gap + offline_js env; two-evaluate harness adaptation for 3 Playwright tests, C10-style disclosure; pushed to `touzenesmy/ImprovementsDev`)
- `ecdf6edf` — C9: adopt upstream Notes rework eb40e40b (#7376) (ADAPT onto fork base `bb5c9c58` in scratch worktree, result `390ada3b` on branch c7376, cherry-picked onto ImprovementsDev as `ecdf6edf`; 262 files, 47375 ins / 4339 del; five intentional fork customizations preserved — quickAdd.js fork version, text.js stopPropagation, cardInteractions closest-guard, sessions.js note-chat graft, four fork-kept test files + isOwnNote superset; src/tools/notes.py adopted verbatim, superseding `b4d12932`; gates: pytest 1428 passed / 17 pre-existing failures + 7 pre-existing env errors, frontend 27 passed / 1 pre-existing failure, node 497 tests 487 pass / 9 pre-existing historyResumeRendering fails; node --check + git diff --check clean; unpushed pending owner approval)
- `5635225e` — fix(agent-loop): keep unexecuted fenced command blocks in the visible bubble (Backlog #17; dev-only, not pushed) (`_visible_response_text` gains `skip_fenced` forwarded to `strip_tool_blocks`, default False so the ~dozen boolean guard call sites are unchanged; per-round display site + final persist site share one gate — a fence survives display only if it did not dispatch as a tool call that round; per-round tool state initialized before the loop fixes latent `UnboundLocalError: used_native` on early-exit paths; 5 new tests red→green pinned, 4/5 red on base; 162 test files referencing agent_loop/tool_parsing pass ≈3,700 tests / 3 shards, focused net 206 passed; remaining sandbox failures reproduced identically at base; ROADMAP status + #17 entry updated; live verification pending a service restart — re-send a "give me the command" prompt in a local-model session and diff `content` vs `round_texts[-1]`)
