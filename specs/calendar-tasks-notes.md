# Calendar, Tasks, And Notes

Last updated: dev@c74f475 | 2026-10-15

## Scope

This spec covers calendar, reminders, tasks, assistant runs, and notes in:

- app route wiring, auth exemptions, and scheduler startup in `app.py`;
- canonical database models in `core/database.py`, with `src/database.py` as a compatibility re-export;
- `routes/calendar_routes.py`, `src/caldav_sync.py`, and `src/caldav_writeback.py`;
- canonical `routes/task/task_routes.py`, compatibility shim `routes/task_routes.py`, `src/task_scheduler.py`, `src/task_endpoint.py`, `src/event_bus.py`, and `src/interactive_gate.py`;
- shared privileged task-action policy in `src/task_action_policy.py`;
- `routes/assistant_routes.py`;
- canonical `routes/note/note_routes.py`, compatibility shim
  `routes/note_routes.py`, `src/builtin_actions.py`, and `src/action_intents.py`;
- agent/tool call sites in `src/tool_index.py` and `src/tool_implementations.py`;
- scoped Codex wrappers in `routes/codex_routes.py`;
- database models `CalendarCal`, `CalendarEvent`, `ScheduledTask`, `TaskRun`, `Note`, and `CrewMember`;
- direct DB CLIs `scripts/odysseus-calendar`, `scripts/odysseus-notes`, and `scripts/odysseus-tasks`;
- frontend modules `static/js/calendar.js`, `static/js/calendar/*`, `static/js/tasks.js`, the `static/js/notes.js` compatibility facade and maintained `frontend/src/features/notes/` graph deployed under `static/js/features/notes/`, and `static/js/assistant.js`;
- tests covering calendar routes/utilities, CalDAV, recurrence, timezone handling, scheduler behavior, task webhooks, notes CLI/tool behavior, and task CLI behavior.

## Calendar

`routes/calendar_routes.py` owns `/api/calendar` behavior: config, multi-account CalDAV CRUD, connection test, sync, local calendar CRUD, event CRUD, recurrence expansion, ICS import/export, quick parse, and user timezone offset handling.

`src.caldav_sync` owns CalDAV fetch/sync. `src.caldav_writeback` owns pushing local changes back to remote calendars. Calendar routes request those behaviors; they do not own CalDAV protocol details.

Runtime behavior:

- local default calendars are created lazily per owner with stable UUID5 candidates. Default creation remains inside the caller's transaction so a failed event write cannot leave an orphaned calendar; SQLite serializes the absent-row check with `BEGIN IMMEDIATE`, other backends recover insert races inside a savepoint, and renamed-owner ID collisions advance through deterministic slots. List-only callers explicitly commit the lazy default.
- route-level no-login calendar access normalizes empty owner values to `ODYSSEUS_FALLBACK_OWNER` or `owner@localhost`, so route-created calendar rows do not use the empty string as their storage owner;
- CalDAV account config lives in per-user prefs as `caldav_accounts`, with the legacy `/api/calendar/config` route reading/upserting the first account;
- recurring rules are expanded server-side, including compound recurrence IDs;
- RRULE expansion is capped and marks truncated responses;
- event datetimes preserve UTC/local metadata through `CalendarEvent.is_utc` where supported;
- CalDAV pull uses a bounded sync window, scopes existing UID lookups to the synced calendar, stamps account ids and remote metadata on local calendars, maps Google principal URLs to event collections, preserves locally-created or writeback-pending events that are not yet remote-owned, and deletes stale in-window remote events only when remote object parsing did not fail;
- CalDAV writeback stores `remote_href`/`remote_etag`, clears `caldav_sync_pending` only after successful remote writes, and leaves create/update/delete pending markers for retry on failure;
- pull and writeback paths always close their `DAVClient`, including discovery,
  database, and remote-write failure paths;
- sync direction can be pull, push, or both, and pending local writeback rows are included even before remote href metadata exists;
- ICS import is per-owner, capped, creates fresh local IDs in the target import calendar, and preserves zero-duration events as visible imported rows rather than dropping them as empty ranges;
- writeback is best-effort and local SQLite remains source of truth when remote writes fail.

Calendar credentials are encrypted at rest and are not returned to clients. CalDAV URL validation rejects unsafe schemes, credentials, fragments, localhost names, bad ports, unsafe IP literals, and hostnames resolving to disallowed addresses, with `ODYSSEUS_ALLOW_PRIVATE_CALDAV=1` as the explicit private-IP escape hatch. CalDAV sync/writeback clients disable redirects so credentials are not followed to another origin. The connection-test client keeps proxy/environment trust disabled but explicitly loads an operator `SSL_CERT_FILE` or `REQUESTS_CA_BUNDLE` when the file exists so private/self-signed deployments use the same CA trust intent as real sync.

## Tasks And Assistant Runs

`src.task_scheduler.TaskScheduler` owns scheduled task execution, next-run computation, strict single-slot execution, queued/running cleanup at startup, overdue next-run advancement, webhook-triggered tasks, notifications, run records, chained tasks, and event-triggered actions.

Cookbook serve scheduling crosses this domain. The Cookbook UI creates `cookbook_serve` scheduled tasks, can mirror them as Cookbook calendar events with `cookbook_event_uid`, and task deletion cleans up the linked event when present, falling back to exact-summary matching for legacy events without a stored UID. Cookbook command execution/lifecycle details stay in `cookbook-hwfit.md`.

`routes.task.task_routes` owns task CRUD, status, manual run/stop/cancel, pause/resume, owner-scoped run/activity history, metadata, onboarding defaults, cache clearing, parse endpoints, and webhook-token regeneration. `app.py` imports the canonical package path; `routes/task_routes.py` replaces its module entry with the canonical module for legacy import and monkeypatch compatibility. Chained-task `then_task_id` values are validated as same-owner relationships on create/update, and scheduler execution also rejects cross-owner or cyclic chains.

`src.tools.system.do_manage_tasks()` translates structured schedules: `day_of_month` is an integer 1–31 for monthly tasks, while recurring `weekdays` names plus `scheduled_time` in UTC `HH:MM` become a cron expression. Conflicting day/cron inputs are rejected. One-off `scheduled_date` values are parsed to naive UTC and must be future dates; recurring schedules reject supplied one-off dates, and invalid cron expressions are refused. A time-only edit of an existing five-field cron rewrites its minute/hour fields while preserving calendar fields and recomputes `next_run`; it does not merely update the legacy display clock.

Task webhook paths are auth-exempt at the app middleware layer only for `/api/tasks/{task_id}/webhook/{token}`. The route still validates active task state plus task-specific webhook token before dispatch.

Task runtime behavior:

- task runs move through queued/running/success/error/skipped/aborted states;
- scheduler/background execution can wait for `src.interactive_gate` to report a quiet foreground window, and running background work can use browser heartbeat/chat-stream activity as a cancellation/defer signal where implemented;
- output targets include chat sessions, notifications, email, and MCP delivery paths;
- LLM and research tasks can carry a built-in `character_id` persona prompt that the scheduler prepends at execution time;
- task-created chat sessions can be foldered under `Tasks`, and startup migration backfills task/research folders for legacy sessions;
- event-bus triggers persist counters and `next_run` before scheduler handoff;
- the in-process scheduler is gated by `ODYSSEUS_INPROCESS_TASKS`, and multiple enabled app processes can double-run work.
- action tasks with `run_local`, `run_script`, `ssh_command`, or
  `cookbook_serve` are admin-only. `routes.task_routes` enforces this on create/update/manual run and hides those actions from `/meta/actions` for non-admin owners; webhook and scheduler execution pause the task and clear `next_run` if an admin-only action belongs to a non-admin owner.
- background LLM task execution uses the background workload path, and the
  scheduler can abort/cancel active in-process task runs when foreground browser activity appears.
- `tidy_research` scans all persisted research files because broken JSON has no trustworthy owner stamp, so it runs only for admins or the explicit auth-disabled single-user operator and refuses regular/pre-setup callers before enumeration.

`routes.assistant_routes.py` owns crew/assistant settings and run-status surfaces that use the scheduler. `TaskScheduler.ensure_assistant_defaults()` currently seeds the personal assistant crew member and pinned assistant session, but no longer auto-creates Morning/Midday/Evening check-in tasks. Existing crew-linked check-in tasks are still rendered and managed when present.

## Notes And Reminders

`routes.note.note_routes` owns notes/todos/reminders, and `app.py` imports that canonical path. `routes.note_routes` replaces its module entry with the canonical module for legacy import and monkeypatch compatibility. Notes are SQLAlchemy `Note` rows and can include due dates, ordering, images, repeat state, AI classification, source/session provenance, and agent session linkage.

Notes CRUD/reorder/reminder routes resolve the acting owner through `require_user()`: auth-enabled anonymous requests fail closed before hitting owner-scoped queries, while documented no-login/single-user modes still resolve to the compatibility owner path.

### Note Content Model

A note is one markdown document, `Note.content`. Checklist items are GitHub-style task lines inside it and images are markdown images. `core/notes_markdown.py` owns the rules; it is stdlib-only so the migration, the routes, the agent tool and the CLI share it without import cycles.

Task-line grammar (`_TASK_RE`): optional spaces or tabs, a `-`, `*` or `+` bullet, one or more spaces or tabs, a `[ ]`, `[x]` or `[X]` box, then the item text to the end of the line. Nesting is two spaces per level, a tab counts as one level, and emitted lines are capped at three levels. Lines split on `\n` only (CRLF counts as one break), not `str.splitlines()`, so numbering agrees with the JS mirror.

Fence rule: a line opening with three or more backticks or tildes starts fenced code, and only a delimiter of the same character that is at least as long closes it (CommonMark). An unclosed fence runs to the end of the document. Task-looking lines inside a fence are code, not items: they are not numbered, toggled, counted for `note_type`, or treated as already present by the migration.

A task's index is its 0-based ordinal among task lines outside fences. `core/notes_markdown.py`, `frontend/src/features/notes/domain/markdownTasks.js` and the interactive task renderer in `static/js/markdown.js` all number the same way, pinned by `tests/fixtures/notes_task_vectors.json`, so a toggle by index means the same line in the API, the agent tool and the UI.

### Derived Fields And Write Compatibility

`content` is the source of truth; the API keeps its shape by deriving the legacy fields on read (`_note_to_dict`):

- `items` is `[{index, text, done, indent}]` from the task lines, or `null` when there are none (so a note written with `items: []` reads back `null`). An item's old `id` and any other key a client sent are not kept;
- `note_type` is `checklist` when the content is only task lines and blank lines, `note` otherwise. `goal` and `draw` are stored modes, not derived (`STORED_NOTE_TYPES`), so the Goals/Today views and drawings keep working;
- `image_url` returns the legacy attachment URL for any note type, including a drawing's canvas. Markdown-only images do not populate this field.
- `body_revision` is an opaque token for the body and its legacy fields. Use the token from the read that supplied the task index or editor contents.

Writers that still send the legacy fields are folded into content server-side, on `POST /api/notes` and `PUT /api/notes/{id}`:

- `items` rewrites the task lines in place (`apply_items_to_content`): the n-th item rewrites the n-th task line, an unchanged line is kept byte for byte, extra items are inserted after the last task line, task lines past the end of the array are dropped, and prose and fenced code are untouched. An item with blank text removes its task line, so the items read back are the array without it. An omitted `items` leaves the task lines alone;
- `image_url` identifies one legacy attachment. A new URL replaces its folded standalone line or adds the reference once. An empty string clears the attachment. Inline Markdown images and ordinary links keep their destinations.
- A `content` write with omitted `image_url` keeps the legacy attachment even when the payload contains only prose. Without `items`, it also keeps old task lines when the new text contains none. Omitted fields retain their compatibility behavior. An explicit `null` on `content`, `items` or `image_url` is refused, because none of them is a column of its own: `PUT` answers 422 `content cannot be null; send an empty string to clear the note.` (`items`: `send [] to remove the checklist`; `image_url`: `remove its image line from content`) before the note is loaded, and saves nothing. The `/api/codex/todos` `update` action answers the same 422, and `manage_notes` `update` returns the message as an error, also for its `checklist_items`. On `PUT`, `null` on a real column (`due_date`, `label`, `color`, `gallery_id`, `agent_session_id`) still clears it. A client that sends back the `items: null` it read from `GET` gets the 422, so leave the key out instead (`null_folded_field_error`).
- Send `replace_content: true` with `content` to replace the complete document. Omitted task lines and images are removed. The server clears the compatibility attachment pointer if its image is absent. The text editor uses this mode for a Markdown document. A legacy field sent explicitly is still applied.
- Send the observed `body_revision` with body edits to reject a stale client edit with HTTP 409. PUT without a token remains available for older callers and conflicts if another body write commits after the server read.

Boot folds older rows on SQLite. Readers project unmigrated fields with `effective_content()`. The first body write folds readable legacy items and the image. Unreadable items survive unless explicitly replaced. See [the migration and rollback notes](../docs/notes-markdown-migration.md).

Clients that relied on persistent checklist IDs, custom item properties, the exact stored `note_type`, or a bodyless index toggle need updating. A mixed note takes the derived type `note` even when it contains tasks.

`content` with `items: []` writes the text without task lines, which is how a client clears a checklist; `content` with a non-empty `items` writes the text as sent and then rewrites its task lines from `items`. A `content` write with neither `items` nor `replace_content: true` (nor `base_updated_at`, which older note windows send with the whole document) keeps the note's existing task lines when the new text has none (`keep_task_lines`) and keeps the legacy attachment line: an API client or agent that edited the prose of a checklist note does not delete its tasks. The note window sends the whole document with `replace_content: true`, so its text is written as is, and a legacy attachment whose line it no longer contains is dropped.

That keeps the CLI, both calendar reminder writers (`routes/calendar_routes.py`, `src/tools/calendar.py`, which now write task lines through `items_to_markdown`), card edits and older API clients working unchanged. A row the boot migration skipped still has legacy `items` or `image_url`; readers use `effective_content()`, which folds both in on the fly (the REST payload, the `manage_notes` list and view, selected-notes chat context, the daily brief, both reminder builders and the CLI), and the first write through the routes or the tool folds them into the row (`fold_legacy_columns`). Unreadable `items` are left in place for the migration to retry. See [`docs/notes-markdown-migration.md`](../docs/notes-markdown-migration.md) for the migration and rollback.

### Checklist Endpoints

- `POST /api/notes/{id}/items/{index}/toggle` flips the done state of task line `index` in content, leaving indent, bullet and text as they were. Its JSON body must carry `body_revision` or `base_updated_at` from the read that supplied the index (`{"body_revision": "<token>"}`); a missing or stale token is 409 with the current note, because a positional flip computed from another version could tick another task. Read the note again and verify the intended task before retrying with its current index and token. Success returns `{ok, item, items, note}`; with a current token, a note without task lines or an out-of-range index is 400. The body may also carry `text`, the task's text as the client saw it (`find_task_index`): when the task at `index` still has that text it is flipped; otherwise the one task with that text is; when that task is gone or the text is now ambiguous, the answer is 409 with `detail = {"message": "That checklist item changed elsewhere", "note": <current note>}`. `done` sets the task to that state instead of flipping it.
- `POST /api/notes/{id}/items` with `{text, indent}` appends one open task after the last task line (or as a new block when there are none), so adding an item no longer PUTs the whole checklist. It needs no token, since it cannot overwrite anything: a lost race re-reads the committed body and appends again, up to `NOTE_WRITE_ATTEMPTS`, then 409. Empty text is 400. It returns `{ok, item, note}`.

The toggle and the append are re-applied to the newer row when another write lands first (see "Stale Writes"), so concurrent ticks and appends all count. Card checkboxes and the window send the task's text with the toggle and redraw from the note a 409 carries; the card's add-item input uses the append route. A card's item edit or removal sends `base_updated_at`; on a 409 the card takes the server copy and repeats the edit once on the item with the same text, and if that item is gone or ambiguous it keeps the server copy and shows "This checklist changed elsewhere. It has been refreshed."

### Note Images

Images are ordinary markdown images in content, `![alt](/api/upload/<id>)`, optionally sized `![](/api/upload/<id> "w=33")`. There is no image field beyond the legacy fold above.

- The note window's image button, a paste carrying image files and a drop of image files all upload through `POST /api/upload`; a multi-file drop is one request. Each image lands as its own block after the block holding the caret (at the end when there is none), and the note saves right away. Pasted or dropped text and HTML still go in as plain text.
- Tapping an image in an editable block opens a menu with S, M and L (`"w=33"`, `"w=66"`, no title) and Remove. A paragraph that Remove leaves empty goes too. When the body is not editable (a view-only window, Markdown source mode), tapping an image does nothing.
- Cmd/Ctrl+Z right after an insert removes the inserted images, until the next edit. The browser's own undo stack never sees the insert.
- `POST /api/upload` refuses with 429 once the same client address has uploaded three or more files in the last 10 seconds (`UploadHandler.max_concurrent_uploads`); one request can still carry several files. The window then shows "Image upload failed" (or "Some images could not be uploaded").
- Sketch opens the drawing canvas as a sheet in place of the body; "Insert sketch" uploads the PNG and inserts it like any other image.
- A card leads with the note's first image: card rendering takes the first `img.md-note-image` out of the rendered HTML and shows it cropped with the existing `.note-card-image` style. The other images are not shown on the card.
- A card renders only the start of its note (`previewSource()` in `ui/cardRendering.js`): the first 40 lines or 2,000 characters (`CARD_PREVIEW_MAX_LINES`, `CARD_PREVIEW_MAX_CHARS`), or for a checklist box the first 200 tasks (`CARD_CHECKLIST_MAX_TASKS`), followed by `…`. The source is cut at a line, so every shown task keeps its index, an open code fence is closed, and the note's first image is still used as the thumbnail when it lies past the cut. A save from the window or a re-read that changed one note redraws that card in place; the grid is redrawn only when the order changes, and the reflow animation reads every card's position before it moves any.
- Removing an image from a note does not delete the upload. Upload cleanup is not automatic: the admin route `POST /api/upload/cleanup` removes uploads that no stored row references and that are older than `cleanup_days` (30). An inline image in note content counts as a reference, sized or not.

The `manage_notes` `content` description gives models the same URL policy and the `"w=33"` / `"w=66"` syntax.

### Stale Writes

Every note payload carries two concurrency tokens: `body_revision`, a hash of the body fields (`owner`, `content`, legacy `items` and `image_url`, `note_type`; `core.note_writes.note_body_revision`), and `updated_at`. A `PUT /api/notes/{id}` that writes the body (`content`, `items`, `image_url` or `note_type`) and every checklist toggle must send one of them back, as `body_revision` or `base_updated_at`. A body write with neither, or with either one stale, is refused with 409 and `detail = {"message": "Note changed. Reload it and retry." (NOTE_BODY_CONFLICT), "note": <current note>}`, so the client can offer the newer copy instead of overwriting it. `body_revision` ignores metadata changes made meanwhile (pin, colour, order, tags); `base_updated_at` asks for exactly the version the client showed. A `PUT` that only changes metadata needs no token.

Every note write is a conditional update (`core/note_writes.py`): `UPDATE … WHERE id = ? AND updated_at = ?`, with the stamp read before the row is loaded, so two writers can no longer both pass the check and have one silently overwrite the other. A body write also runs `guard_note_body` right before that commit, which checks the row still holds the body the write was computed from (a migration can change the body without moving `updated_at`) and takes the write lock; calling it earlier would hold SQLite's lock for the whole request. A `PUT` with `base_updated_at` that loses that race gets the 409 above. A `PUT` with `body_revision` only, a metadata-only `PUT`, a toggle with `body_revision` and an append are re-applied to the newer row, re-checking the token, up to `NOTE_WRITE_ATTEMPTS` (5) times, then 409. `POST /api/notes/{id}/versions/{vid}/restore` takes either token optionally.

### Size Limits

Every string a note stores has a limit, in characters (`src/constants.py`): `NOTE_CONTENT_MAX_CHARS` (1,000,000) for `content`, `NOTE_TITLE_MAX_CHARS` (1,000) for `title`, `NOTE_LABEL_MAX_CHARS` (1,000) for the tags (`label`), and `NOTE_FIELD_MAX_CHARS` (512) for each of `color`, `due_date`, `repeat`, `note_type`, `source`, `session_id`, `gallery_id` and `agent_session_id`. `core.note_writes.size_refusal()` checks the fields as the write would leave them, and refuses a field past its limit only when the write makes it longer than it was, so a note stored before the limits can still be trimmed, ticked and edited down. `POST` and `PUT /api/notes`, and the checklist append, answer 413 with `detail = {message, field, length, limit}` and save nothing; `manage_notes` (and so the Codex todo bridge) returns the same message as an error. The note window shows the message with "Shorten it to save. Your edits are kept on this device." until an edit brings the note back under the limit (`sizeRefusal` in `domain/noteRules.js`), and a card's checklist edit shows it as its error.

### Note Versions

`core/note_versions.py` keeps each note's earlier versions in `note_versions` (`NoteVersion`: `note_id` with a foreign key to `notes.id` `ON DELETE CASCADE`, `owner`, `created_at`, `source` `agent`, `user` or `restore`, `session_id` for an agent edit, `author` for the account that saved, `fields` and a `digest`). The table is created by `create_all`. A version is the note's `UNDO_FIELDS` (title, content, items, colour, tag, pin, reminder, type) exactly as stored just before a change, written in the same transaction as the change:

- before every agent write through `manage_notes` (`update`, `toggle_item`), from a chat started from the note or from any other chat;
- before a save of the user's (the note window, a ticked task, an added task) when the latest version is older than `NOTE_VERSION_USER_GAP_SECONDS` (10 minutes), was not a save of the user's, or was another person's, so typing keeps one version per pause;
- before a restore and before the agent Undo, so either can be undone.

A write that leaves those fields as they were keeps nothing. A note keeps at most `NOTE_VERSIONS_MAX` (50) versions and `NOTE_VERSIONS_MAX_CHARS` (10,000,000) characters of them (the stored `fields`), oldest dropped first, except the newest and, for each `author`, their newest version and the one after it (the note as their last save left it); until the owner has a version of their own, the oldest version (the note as created) counts as theirs. Those can take a note past either limit, by at most two versions per author. Every delete path (the route, `manage_notes delete`, calendar reminder cleanup, account purge, admin wipe) deletes them with the note.

Owner only; a collaborator gets 403, and a collaborator's edits are versions in the owner's history under their name:

- `GET /api/notes/{id}/versions` lists versions newest first without their full text: a preview, `summary` (who made the change and what it did, computed when the list is read from each version and the next newer one, the note itself for the newest), `chat_title` and `chat_exists` for an agent version (the owner's chats only).
- `GET /api/notes/{id}/versions/{vid}` returns one version in full.
- `POST /api/notes/{id}/versions/{vid}/restore` takes `base_updated_at`, answers 409 with the current note when the note moved on before or during the write, and 409 when an upload the version shows has been deleted (the reservation rule every write follows). Its response carries `undo_version_id`, the version the restore kept.

The owner's note payload carries `version_count`.

### Note Sharing

A note has one owner, `Note.owner`, and any number of collaborators, one `NoteShare` row each (`note_shares`: `id`, `note_id` with a foreign key to `notes.id` `ON DELETE CASCADE`, `shared_with` as a lowercased username, `permission` `view` or `edit`, timestamps; unique index `ux_note_shares_note_user` on `(note_id, shared_with)`). The table is created by `create_all`; nothing in `notes` changes. `core.notes_sharing.note_access()` is the one place that turns this into capabilities, and the routes and the agent tool both ask it:

| Caller | read | write (content, title, tasks) | manage (pin, archive, order, delete, owner-only fields) | share |
| --- | --- | --- | --- | --- |
| Owner | yes | yes | yes | yes |
| `edit` collaborator | yes | yes | no | no |
| `view` collaborator | yes | no | no | no |
| Anyone else | no | no | no | no |

Access checks (`note_access`) and grants compare usernames trimmed and lowercased, and `""` and `None` are the same "no user" value. Listing the caller's own notes (`GET /api/notes`) and the owner side of an account rename match `Note.owner` exactly as stored.

Owner-only fields (`OWNER_ONLY_FIELDS`): `pinned`, `archived`, `sort_order`, `agent_session_id`, `color`, `label`, `due_date`, `repeat`, `note_type`, `gallery_id`. A collaborator's `PUT` that sets any of them is refused with 403 `Only the note's owner can change: <fields>`; `/pin`, `/archive` and `DELETE /api/notes/{id}` need `manage`.

Status codes (`_load_note`): a caller without read access gets the same 404 `Note not found` as a missing note, so the routes are not an existence oracle. A `view` collaborator who writes gets 403 `This note is shared with you as view only`; a collaborator asking for `manage` or `share` gets 403 `Only the note's owner can do that`.

`GET /api/notes` returns the caller's notes, then, in the active view only, the active notes shared with them, plus `me` (the caller's username). The response carries a strong `ETag` over its exact body (`Cache-Control: private, no-cache`), and a request whose `If-None-Match` names it gets 304 with no body; the tag changes whenever anything the caller would see changes, including a collaborator's edit or a deletion. Every payload carries `is_owner`, `shared_by`, `my_permission` (`owner`, `edit` or `view`), `can_edit`, `is_shared` and `shared_with`. The roster, `shared_with`, goes to the owner only: a collaborator learns who shared the note and their own permission, never who else has it. A collaborator's copy also has `session_id`, `agent_session_id`, `ai_classification` and `ai_content_hash` nulled.

Routes:

- `GET /api/notes/share-targets` (`can_share_notes`) answers `{users, directory}`. For an admin, `users` lists the other accounts' usernames and `directory` is true. For anyone else, and in single-user mode, `users` is empty and `directory` is false: they share by typing the exact username, and the popover shows a username field in place of the list. It is declared before `GET /{id}` so the literal path is not read as an id.
- `GET /api/notes/{id}/shares` (owner) returns `shared_with`.
- `POST /api/notes/{id}/share` with `{users, permission}` (owner, `can_share_notes`) upserts grants: sharing again with another permission flips it. Names are trimmed and matched without regard to case. A name no account has refuses the whole request with 404 `No account with that name` (`NO_SUCH_ACCOUNT`) and writes nothing; the note is checked first, so on a note the caller can't share the answer is the usual `Note not found`. The owner and blanks are skipped. It returns `shared`, `skipped` and the new `shared_with`. A permission other than `view`/`edit` is 400, and an unreadable account list is 503. The 404 still tells a caller whether a name they guessed is an account; that is accepted for now, since the list itself is no longer handed out.
- `DELETE /api/notes/{id}/share/{username}`: the owner removes anyone; a collaborator can remove only themselves, which is how they leave a note (`left: true`).

`GET /api/notes/{id}/media/{upload_id}` serves an upload to anyone who can read the note, only when the note's content references that upload, and only when the upload belongs to the note's owner or a current collaborator; anything else is 404. It serves images only: PNG, JPEG, GIF, WebP, AVIF and BMP inline (`NOTE_MEDIA_INLINE_TYPES`), SVG as an attachment (`NOTE_MEDIA_ATTACHMENT_TYPES`, so an `<img>` still shows it but opening the URL downloads it), and every other type is the same 404, always with `nosniff`. A collaborator's images stop loading through the note once they leave or are removed; the owner can insert their own copy. `/api/upload/{id}` stays owner-only, so on a shared note the renderer (`opts.mediaNote`) rewrites each `/api/upload/<id>` image to the note-scoped path. Only the rendered `src` changes: stored markdown keeps `/api/upload/<id>`, and the serializer writes it back that way. Read access to a note therefore never reaches an upload the note does not show.

Writes reserve only the uploads they add (`_reserve_new_note_uploads`), read from the note as it will be stored (`_note_upload_refs`: content with any legacy fields folded in, plus `image_url` and `color`), not from the request fields, on create, update and append and in `manage_notes` `add` and `update`. Uploads already in the note were reserved by whoever inserted them, possibly the owner or another collaborator, so re-reserving them as the writer would refuse every save. One edge remains: if someone removes an image another account uploaded, saves, then restores it and saves again, that save is refused with 409, because the image counts as new.

Deleting a note deletes its grants. The route, `manage_notes delete` and calendar reminder cleanup (`_delete_calendar_reminders_for_event`) delete them explicitly (`delete_note_shares`) as well as through the cascade; the admin wipe and `scripts/odysseus-notes delete` rely on the `ON DELETE CASCADE` foreign key alone, which SQLite enforces because the engine turns `PRAGMA foreign_keys` on for every connection. Renaming an account re-points its grants in the rename transaction (`rename_shared_user`); when the new name already holds a grant on the same note, the two merge and keep `edit` over `view`, and a grant on a note the new name owns is dropped. Deleting an account deletes the notes it owns. Before the account is removed, the admin delete route checks the deletion is allowed (`can_delete_user`) and calls `purge_notes_owned_by()`, which in one transaction removes every note whose trimmed, lowercased `owner` is the account, their grants (explicitly and through the cascade) and their `note_legacy_fields` rows, so the migration rollback cannot bring them back, plus every grant naming the account on other people's notes. Notes with `owner IS NULL` and other accounts' notes are never touched, an empty name deletes nothing, and a second run finds nothing and returns zeros. Collaborators lose the deleted notes. If the purge fails, it rolls back, the account is kept and the route answers 500 "The account's notes could not be removed, so the account was kept. …", which the admin UI shows; retrying is safe. If the purge succeeds and `delete_user` then fails, the notes are gone and the account stays (400); deleting again finishes the job. A successful deletion answers `{"ok": true}`. Uploads the notes referenced are not deleted; they become unreferenced and go with the next admin `POST /api/upload/cleanup` once older than its 30-day cutoff.

Single-user mode (no account boundary: auth disabled, loopback bypass, or unconfigured first run, where `require_user()` resolves no user) has nothing to share: every note stays fully accessible as before, `share-targets` is empty with `directory: false`, and `POST /share` answers 400 `Sharing needs signed-in accounts`.

`can_share_notes` is a default privilege (`core/auth.py:DEFAULT_PRIVILEGES`, on for every account; admins always have it), shown as "Share notes" under Settings → Users. It gates `share-targets` and `POST /share`; removing people and leaving do not need it.

Reminders stay the owner's: the scheduler's note scan and `/fire-reminder` only fire for the owner, and the browser reminder loop, due badges and "Clear past" count only the caller's own notes. A note shared with the caller still carries its owner's `due_date`, but its card never glows or pulses for it (`_hasActiveReminder()` is false on a note that is not mine).

### Note Rendering

Note cards and the note window render content with `mdToHtml(content, {tasks: 'interactive', images: 'notes', dialect: 'notes'})` (`_renderNoteMarkdown` in `frontend/src/features/notes/index.js`). Only Notes passes these options: the note window adds `sourceMap: true` (see "Notes Frontend State And Lifetimes"), and the chat's note context cards render with `images: 'notes', dialect: 'notes'` and static task boxes. Rendered task rows also get the existing `.note-checkbox` classes, so the card, mobile and select-mode handlers apply to them unchanged.

- `tasks: 'interactive'` numbers task lines on the raw source with the fence rule above, before any other pass, and renders them as `li.md-task[data-task-index]` rows with a `role="checkbox"` box. A task line that lands where a list cannot render (inline code, a `<details>` block) keeps its text but is not clickable.
- `images: 'notes'` loads images from this origin only: an `/api/upload/<id>` path, a base64 `data:image/` PNG, JPEG, GIF, WebP or SVG URL (as an `<img>`, SVG runs no script and loads nothing), or a same-origin `blob:` URL (`noteImageSrc`). An upload written with another host in front (`http(s)://<old host>/api/upload/<id>`, no query or fragment, `noteUploadElsewhere`) loads from this server by its path and the other host is never contacted; once it has loaded, the next edit saves its path only (`ui/noteImages.js`), and one this server does not have keeps its address as written. An image whose file is missing shows a frame with its alt text, or "Image not found" (`.note-image-missing`, `ui/noteImages.js`), whose menu still edits or removes it; nothing about the frame is written back. Any other markdown image renders as a plain link, unless the viewer turned on "Show external images in notes" (Settings, Appearance; the per-user pref `notes_show_external_images` through `/api/prefs`, read by `application/externalImages.js`, off by default). With it on, an `https:` markdown image (`noteExternalImageSrc`) renders as an image in the window, the cards and the chat's note cards, with `referrerpolicy="no-referrer"`, `loading="lazy"` and no `crossorigin`; `http:`, protocol-relative and other schemes stay links, and raw HTML `<img>` is never opted in: the renderer marks the images it built with a per-render nonce (`data-ody-external`) that `scrubNoteHtml` checks and removes. The setting is the viewer's, so a collaborator who keeps it off never fetches an image the owner embedded, and the note window reads it once when it opens. What is saved is the same either way. Raw HTML that survives the allowed-HTML sanitizer can still name a resource, so the rendered markup is parsed on an inert `<template>` as the last notes pass (`scrubNoteHtml`, after the dialect's escapes are restored) and cleaned: a `src` that is not a notes image source is removed, as are `srcset`, `poster`, `background`, `ping` and `xlink:href`, and a `style` that names any URL-taking CSS function (`url(`, `image-set(`, `image(`, `cross-fade(`, `element(`, `src(`, `paint(`, `@import`, `expression(`, matched after CSS escapes are decoded) is dropped whole. With the external images setting off, displaying a note therefore never makes the browser fetch a third-party URL, whoever wrote the note; with it on, only the `https:` markdown images above are fetched. This is the notes policy only: chat messages render with the default renderer (`imageHtml` in `static/js/markdown.js`), which does load external markdown images.
- The same pass removes every `on*` attribute and keeps a link target (`href`, `xlink:href`, `action`, `formaction`) only when it is `http`, `https`, `mailto`, `tel`, a path or an anchor (`NOTE_LINK_SCHEMES`), so an escape such as `javascript\:` cannot carry a scheme past the sanitizer. In the note window a plain click or a tap on a link opens it in a new tab (`noopener,noreferrer`), only when its target passes the link menu's check (`normaliseLinkUrl`); a drag, a click that leaves a selection and a Shift or Alt click stay edits, and the caret gets into a link with a click beside it or the arrow keys, where Cmd/Ctrl+K opens the link menu. An image shown as a link chip opens on Cmd/Ctrl+click only, so a stray click never loads it.
- `color` is one of the palette names (`NOTE_COLORS`: red, orange, yellow, green, blue, purple; the same list as `COLORS` in `ui/colors.js`), empty for none, or `bg:/api/upload/<id>` for a picture background (`normalize_note_color`). A `bg:` value with an `http(s)` origin in front, as older clients wrote it, is stored as the bare path. Anything else is 400 from the routes, a tool error from `manage_notes` and a non-zero exit from the CLI. Cards turn only a palette name into a class and only an upload path into a style, so a value stored before this check is ignored.
- A note image's title `w=N` is its width in percent of the note, clamped to 5..100 and rendered as `data-w` plus an inline width (`noteImageSize`); 100 writes nothing, and any other title stays a title. Note images get `class="md-note-image"`, `loading="lazy"` and `decoding="async"`.
- `dialect: 'notes'` is what the note editor writes back. A backslash escapes one markdown character (`` \ ` * ~ # - + . > | $ < _ ! [ ] : ``), so typed `2 \* 3 \* 4` stays text; code spans and `\[ … \]` / `\( … \)` math keep their backslashes. Indented `- ` and `* ` bullets nest (two spaces per level, up to three), and an ordered list that starts at a number other than 1 keeps it as `<ol start>`.

Reminder policy:

- "remind me at 5pm" should become a todo/note with a due date;
- calendar event alarm/reminder UI writes reminder Notes;
- calendar events are for scheduled time blocks, meetings, appointments, or explicit calendar requests;
- creating a calendar event named "Reminder" does not create notification behavior.

Built-in reminder/persona prompt text is mirrored server-side for reminder synthesis and scheduled task execution; frontend persona selectors are UI over that server-owned id map, not the authority.

Reminder dispatch is Note-owned:

- `dispatch_reminder()` owns browser, email, ntfy, generic webhook, in-app notification, optional LLM reminder text, and dedupe behavior;
- the scheduler note scanner calls note-ping actions for backend due-note delivery with per-owner notification state, and calendar-event reminders are treated as Note-owned reminders rather than separate scheduler event pings;
- the notes frontend has a browser-tab fallback for visible sessions;
- calendar frontend reminder UI stores reminder records as Notes, not calendar-event notification jobs.

Reminder text comes from one builder, `core.notes_markdown.reminder_body()`, shared by `/api/notes/fire-reminder` and the scheduler's `action_ping_notes()`: the note's prose with task lines removed (first 400 characters), then `Pending (N):` and up to eight open tasks as `- text` lines, with `...and K more` past that. A note with tasks but none open gets its prose, or `N items`; a note with no task lines gets its first 400 characters. The text is plain words (`reminder_text()`): image markdown is dropped, a link becomes its text, heading and quote markers go, fenced code stays as written, and a task that is only an image is not listed. The browser's local notification follows the same rules (`reminderBody` in `domain/noteRules.js`), and both are pinned by `tests/fixtures/notes_reminder_vectors.json`. The synthesis filter that drops an echoed "Pending" line matches `Pending (N):`. The daily brief (`action_daily_brief()`) lists up to three open tasks from any note with task lines, not only `note_type == "checklist"`, and skips the calendar's own reminder notes, which its Calendar section already covers.

Email/ntfy failures degrade into channel result fields rather than blocking every reminder path. ntfy and generic webhook reminder URLs run through outbound URL safety checks, with `REMINDER_WEBHOOK_BLOCK_PRIVATE_IPS` controlling whether private/LAN targets are allowed. ntfy notification titles are converted to ASCII with replacement and capped at 200 characters before entering HTTP headers. Reminder dedupe uses owner-scoped cache files under `data/`.

`src.builtin_actions.action_ping_notes()` counts delivery only when `dispatch_reminder()` reports success for the configured browser/email/ntfy/webhook channel. Typed receipts in `data/note_pings_<owner-slug>.json` record time and channel. A browser fallback or legacy timestamp does not prove external delivery: the next eligible scan retries the configured external channel without queueing the recent browser fallback again. The scanner reloads dispatcher-owned receipts before pruning so it cannot replace a successful channel receipt with a timestamp; total delivery failure is not checkpointed. Retries occur only within 90 seconds of the due time, while recent matching-channel receipts suppress delivery for 25 minutes. Existing retry tests cover webhook/ntfy failures, legacy receipts, browser dedupe, total failure, and receipt-preserving pruning; live channel delivery remains separate validation.

## Agent, Codex, And CLI Surfaces

`do_manage_tasks`, `do_manage_notes`, and `do_manage_calendar` own agent-side writes. `do_manage_calendar` supports batch event creation plus list range aliases (`start`, `start_time`, `start_date`, `range_start`, `from`, `dtstart`, `since`, and matching end aliases), calendar name/short-id lookup, importance/tag aliases, and reminder offsets expressed as numbers, minute/hour words, or common abbreviations such as `min`/`mins`/`hr`/`hrs`. If a model supplies a loose `query`, `date_range`, or `range` without explicit start/end datetimes, `list_events` returns an error asking the caller to resolve the range and call again instead of guessing. Event classification reads `Memory.text` for personal context before LLM classification. `src.tool_index` encodes the reminder policy that notes/todos own reminders while calendar events own time blocks.

Agent native tool owner handling is not uniform today. `do_manage_tasks()` filters lists only when `owner` is truthy and creates tasks with the passed owner, so `owner=None` can create legacy/null-owner tasks. For authenticated/non-empty owners, edit/delete/pause/resume/run require an exact stored owner match and reject both cross-owner and null-owner rows; `owner=None` retains single-user compatibility. `do_manage_notes()` list/query behavior distinguishes `None` from `""`, with `None` acting as broader single-user compatibility while `""` filters to empty-owner rows in some paths. `do_manage_calendar()` query helpers filter only when owner is not `None`, while calendar creation routes through the calendar fallback owner for default calendars. These are compatibility behaviors, not a cross-user sharing model.

Note and calendar route/tool writers owner-reserve any canonical internal upload references in content, checklist/color/image fields, descriptions, and locations before their database writes. Missing or wrong-owner uploads fail the write instead of creating a dangling durable reference; reservations serialize with upload cleanup.

Chat forwards browser timezone offset and IANA timezone name so natural-language note/calendar tools can anchor dates to the user clock. A valid IANA zone wins over the fixed offset for current-time/DST reasoning; invalid or absent names fall back to the offset and then server-local/UTC compatibility behavior. Chat can auto-promote note/calendar/reminder intents to agent mode.

Codex todo/calendar wrappers enforce bearer-token owner and `todos:*` or `calendar:*` scopes, then delegate to note/calendar behavior as the token owner. Normal calendar/task/note routes are current-user/cookie routes and should not be treated as scoped bearer-token APIs unless they explicitly use token owner/scope policy.

Direct DB CLIs are local compatibility tools. They bypass HTTP route behavior, CalDAV writeback, and some owner/timezone parsing policy.

## Event Bus

`src.event_bus` owns event-triggered task counters and scheduler handoff. Current emitters include chat/session/document/memory/research/email/skill paths. Ownerless events resolve to a primary configured user instead of broadcasting to every owner.

The current event bus is not a calendar-event emitter despite the adjacent calendar/task/reminder domain.

## Timezone And Date Semantics

- calendar events store offset-aware input as UTC/naive fields plus `is_utc`;
- note `due_date` uses ISO-like strings interpreted through note/tool parsers;
- chat forwards browser UTC offset into `routes.calendar_routes` request-local state for natural-language date anchoring in calendar/note tool parsing;
- generic scheduled task clock times are stored as UTC values after local conversion;
- assistant check-ins can use an IANA timezone on `CrewMember`, with UTC fallback.

Dateutil fallbacks strip timezone-aware parser results back to the naive-UTC contract before recurrence/window comparisons. Calendar agent list tools accept current range aliases implemented by `src.tool_implementations`, and equal/same-day start/end ranges are normalized to a one-day window instead of silently returning no rows.

Natural-language parsers prefer time-first interpretations for short reminder/event phrases where the user supplies a clock time before a date phrase.

Calendar frontend week-start preference is browser-local (`cal-week-start`) with Monday/Sunday controls; it is not persisted as a server preference.

Natural-language date parsing and timezone behavior are compatibility-sensitive and need route/tool/frontend regression coverage when changed. Request-local timezone context is ephemeral and must not be persisted as user state. A valid browser IANA timezone is authoritative over a possibly stale or wrong-sign fixed offset because it carries daylight-saving rules.

## Degraded And Optional Behavior

- CalDAV sync no-ops with shaped errors when unconfigured, invalid, offline, or missing the optional `caldav` dependency.
- CalDAV writeback failures are non-fatal to local calendar writes and are mostly visible through logs.
- Missing or invalid `croniter` rejects cron schedules or yields no next run.
- Missing timezone support falls back to UTC or legacy behavior.
- ICS import depends on `icalendar`; missing dependency can fail before route-shaped error handling today.
- Notes reminders can still use local browser fallback when backend email/ntfy channels fail.
- App backup import/export does not currently include calendar events, scheduled tasks, task runs, or notes; calendar ICS import/export is separate and calendar-only.

## Security And Provenance

Calendar, task, note, and assistant routes are owner-scoped for normal users. Legacy null-owner behavior is compatibility-sensitive and should not silently grant authenticated owners broad mutation rights.

Because auth-disabled chat owners can arrive as `None`, tool-created rows may not use the same owner value as route-created rows. Multi-user or owner-model changes must audit both route and agent paths.

Task creation/update/manual run/webhook/scheduler execution blocks shell-like and Cookbook serve action types for non-admin users through `src.task_action_policy`, and tool security blocks privileged task/calendar tools for non-admin use. Assistant defaults reject synthetic owners such as `api` and `internal-tool`.

Note routes store caller-provided `source`, `session_id`, `image_url`, and agent-session provenance. Canonical internal upload references in persisted note/calendar fields are owner-reserved before writes, and upload-backed bytes remain protected when fetched through upload routes. Arbitrary non-upload image/provenance URLs are not otherwise normalized or validated by note storage.

## Testing Coverage

Existing coverage is strongest around CalDAV URL hardening/writeback, client cleanup and operator CA handling, bidirectional/pending CalDAV sync markers, CalDAV UID calendar scoping, calendar recurrence/timezone helpers, owner-scoped calendar basics, exact-owner task-tool mutations, scheduler restart/cancel/next-run behavior, webhook auth-exemption source shape, canonical/legacy note-module identity, note-route unauthenticated fail-closed behavior, note/calendar attachment reservations, notes CLI/tool due-date behavior, calendar reminder abbreviation parsing, task CLI preview, task persona fields, and same-owner chained task validation.

Route-level coverage is thinner for full calendar route behavior, task CRUD/security/run controls, live webhook token dispatch, notes owner CRUD/reminder delivery, assistant defaults/run status, event-bus triggers, Codex todo/calendar scopes, and frontend panel wiring.

## Calendar Reminder And Invitation State

Calendar event responses now include reminder note id, due time, minutes-before, and source-email provenance. Create/update accept `reminder_minutes`; an explicitly supplied null clears the reminder, while omission preserves it. Reminders are owner-scoped `Note` todos with calendar label/source. Passed events skip creation, and a reminder whose intended time passed is clamped to now. Legacy matching uses generated title plus due time rather than an event UID; deleting reminders uses the title/source/owner match, so similarly named events remain a compatibility-sensitive boundary. `GET /api/calendar/events/{uid}` resolves recurring occurrence IDs back to the owner-visible base event.

`src/email_calendar_import.py` owns invitation revision state through `EmailCalendarInvitation`: identity hashes owner, normalized sender, ICS UID, and optional recurrence id instead of letting untrusted ICS UIDs address arbitrary local events. Sequence/DTSTAMP ordering suppresses stale replays, cancellation wins equal-version ties and leaves tombstones, and detached occurrences exclude their original series instance. Fixed striped file locks serialize imports across processes. Unsupported reply methods are ignored, and `THISANDFUTURE` revisions require a replacement series.

Task create/update persist sealed `request_authority_json`; execution binds that authority to LLM/research work rather than deriving permission from task output. Task endpoint resolution uses owner-visible registered endpoint bases or their exact derived chat URL before runtime credentials are attached; scheme, host, effective port and full trimmed path must match, with no userinfo, parameters, query or fragment. Legacy shared endpoint visibility is retained. The scheduler helper catches credential resolution exceptions and can continue with empty headers, so this is not a universal no-network-on-resolution-failure guarantee. Authority/effect contracts are owned by `src/agent_runtime`, not the scheduling layer.

## Scheduler Cache And Native Task Details

Scheduler `_cached` requests share one pending future per key with a TTL. Waiters shield the shared work from their own cancellation; completion/failure removes only the matching pending future, and failures can retry rather than being cached as success. Endpoint discovery separately caches successful empty Tailscale results, while discovery failures do not become successful empty cache entries.

Task/assistant endpoint updates accept registered owner-visible routes, canonicalize empty values to no override and reject invalid routes. Local shell/script/Cookbook scheduled actions require their sealed native backend capability; missing capabilities fail closed and raw external/SSH execution cannot borrow it. Headless task/background continuations close their streams in the originating task, preserve authority, honor replacement final responses and distinguish provider failure from successful completion.

`NotificationLog` GET is owner-scoped and non-consuming, defaults to 200 rows and clamps to 1000. Notification insert title/body limits are 200/2000 characters; notification text does not grant task authority. Calendar reminder matching is legacy title/source/owner-based rather than UID-linked: nearest eligible due time within zero to seven days of the base event start can match, while deletion removes all same-title matches rather than discriminating by exact alarm time. Negative offsets clamp to zero, passed events do not create reminders, passed alarm time clamps to now, explicit null clears and omission preserves.

## Notes Frontend State And Lifetimes

The canonical Notes composition entry owns one `createNotesState()` instance, injected HTTP/storage/notification ports, application workflows and UI factories. Domain modules own note rules and local-time recurrence. Application modules own query/order, optimistic submission/card/checklist/deletion, selection, drafts, agent actions and reminders; UI modules delegate mutations and transport through those operations. The legacy facade preserves default/named open/close/toggle/new/openNote/badge methods and aliases, including named-only reminder-dot dismissal, without exposing mutable state.

Background startup is idempotent: after three seconds it loads active notes, then starts a 30-second reminder interval and immediate check. Close/minimize/force-close dispose panel resources but leave that page-owned interval running. Scans use the current shared note collection, skip archived/date-only/fired notes, fire within the previous minute, and advance or mark older reminders; archived-only/error-cleared lists can still defer active reminders. Server synthesis has a 1.5-second local-notification fallback, with toast/highlight persistence. This browser path remains separate from backend delivery receipts.

Drafts persist synchronously on input/change and serialize existing-note network autosaves after 500 ms; successful saves clear only the matching draft, while failure/new/drawing drafts remain recoverable. Canvas bitmaps are not draft JSON. Explicit drawing save awaits PNG upload before optimistic submission. Selection dispatches `odysseus:notes-context-selected` synchronously and exits only when the consumer sets `accepted`; chat retains context/session authority. Closing releases owned portals/listeners/gestures/observers, and late fetch/masonry work checks panel connectivity/open state. It does not add universal async generation guards: fetch remains last-completion-wins, optimistic creation replaces the first remaining temporary note, and bulk actions can swallow individual failures before refetch/reporting requested counts.

## Current Gaps

- `do_manage_notes()` should match HTTP note-route owner behavior for legacy null-owner notes.
- Auth-disabled agent tools can produce or read broader owner scopes than route handlers because they receive `owner=None`; tasks, notes, and calendar need aligned policy/tests.
- Task webhook tests should keep exercising live route token behavior and
  admin-only action blocking, not only middleware/source strings.
- Reminder delivery needs tests across frontend `/fire-reminder`, backend `dispatch_reminder()`, scheduler note pings, channel degradation, and dedupe.
- Codex todo/calendar scope and owner mapping needs dedicated regression coverage.
- Direct DB CLIs need either documented route-bypassing support status or shared helpers to avoid owner/timezone/writeback drift.
- `scripts/odysseus-webhook` builds the live `/api/tasks/{task_id}/webhook/{token}` path with percent-encoded path segments; its direct DB token rotation/revocation behavior remains a local compatibility surface.
- Assistant default documentation/code comments still mention check-ins that are no longer auto-seeded.
- App backup import/export does not cover the calendar/task/note rows described by this spec.
