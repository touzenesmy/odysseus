"""Delayed list reads must not restore state invalidated by an owner mutation."""

import asyncio
import threading
from contextlib import contextmanager

from routes.email import email_helpers
from routes.email import email_routes as er


def _route_endpoint(router, name):
    for route in router.routes:
        if getattr(route, "name", "") == name:
            return route.endpoint
    raise AssertionError(f"route not found: {name}")


def _list_kwargs(**overrides):
    kwargs = dict(
        folder="INBOX", limit=50, offset=0, filter="all", from_addr=None,
        account_id="acct", has_attachments=0, date_from=None, date_to=None,
        cached_only=0, cache_bust=None, refresh=1, owner="alice",
    )
    kwargs.update(overrides)
    return kwargs


def _cache_key(router):
    make_key = router._email_pool["list_cache_key"]
    return make_key("acct", "INBOX", "all", 50, 0, "") + (0, "", "", "alice")


class Mailbox:
    def __init__(self, fetched=None, release=None):
        self.fetched = fetched
        self.release = release

    def select(self, _folder, readonly=False):
        return "OK", [b"1"]

    def uid(self, command, *args):
        if command == "SEARCH":
            return "OK", [b"42"]
        if command == "FETCH":
            if self.fetched is not None:
                self.fetched.set()
                assert self.release.wait(5), "timed out waiting to release the list fetch"
            return "OK", [(
                b"1 (UID 42 FLAGS () RFC822.SIZE 100 RFC822.HEADER {20}",
                b"Subject: Example\r\n\r\n",
            )]
        if command == "STORE":
            return "OK", []
        raise AssertionError(f"unexpected IMAP command: {command}")

    def logout(self):
        pass


def _install_routes(monkeypatch, tmp_path, mailbox):
    database = tmp_path / "email.db"
    monkeypatch.setattr(email_helpers, "SCHEDULED_DB", database)
    monkeypatch.setattr(er, "SCHEDULED_DB", database)
    email_helpers._init_scheduled_db()

    @contextmanager
    def mutation_mailbox(*_args, **_kwargs):
        yield Mailbox()

    monkeypatch.setattr(er, "_start_poller", lambda: None)
    monkeypatch.setattr(er, "_POOL_HOOKS", {})
    monkeypatch.setattr(er, "_imap_connect", lambda *_args, **_kwargs: mailbox)
    monkeypatch.setattr(er, "_imap", mutation_mailbox)
    monkeypatch.setattr(er, "_record_email_received_events", lambda *_args: None)

    router = er.setup_email_routes()
    return (
        router,
        _route_endpoint(router, "list_emails"),
        _route_endpoint(router, "mark_read"),
    )


def _start_list(endpoint):
    outcome = {}

    def run():
        try:
            outcome["result"] = asyncio.run(endpoint(**_list_kwargs()))
        except BaseException as exc:
            outcome["error"] = exc

    thread = threading.Thread(target=run, name="paused-list-request")
    thread.start()
    return thread, outcome


def _finish_list(thread, outcome):
    thread.join(timeout=5)
    assert not thread.is_alive(), "list request did not finish"
    if "error" in outcome:
        raise outcome["error"]
    return outcome["result"]


def test_inflight_list_cannot_restore_stale_index_or_response_cache(monkeypatch, tmp_path):
    fetched = threading.Event()
    release = threading.Event()
    router, listing, mark_read = _install_routes(
        monkeypatch, tmp_path, Mailbox(fetched=fetched, release=release),
    )
    er._email_index_upsert("alice", "acct", "INBOX", [{
        "uid": "42", "subject": "Example", "flags": "", "date_epoch": 1,
    }])

    thread, outcome = _start_list(listing)
    try:
        assert fetched.wait(5), "list fetch did not reach the pause point"
        mutation = asyncio.run(mark_read("42", folder="INBOX", account_id="acct", owner="alice"))
        assert mutation["success"] is True
    finally:
        release.set()

    # The original caller may receive its stale snapshot, but neither shared
    # store may be repopulated after the successful mutation.
    result = _finish_list(thread, outcome)
    assert result["emails"][0]["is_read"] is False
    assert router._email_pool["list_cache_get"](_cache_key(router)) is None
    rows, _, _ = er._email_index_list("alice", "acct", "INBOX", "all", 50, 0)
    assert rows[0]["is_read"] is True


def test_unchanged_generation_allows_index_and_response_cache_writes(monkeypatch, tmp_path):
    router, listing, _mark_read = _install_routes(monkeypatch, tmp_path, Mailbox())

    result = asyncio.run(listing(**_list_kwargs()))

    assert result["emails"][0]["is_read"] is False
    cached = router._email_pool["list_cache_get"](_cache_key(router))
    assert cached is not None
    assert cached["emails"][0]["uid"] == "42"
    rows, _, _ = er._email_index_list("alice", "acct", "INBOX", "all", 50, 0)
    assert len(rows) == 1
    assert rows[0]["uid"] == "42"
    assert rows[0]["is_read"] is False
