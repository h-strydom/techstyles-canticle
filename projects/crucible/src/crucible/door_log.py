"""Writes every call of the window into the log: what was asked, how long it took, and what was refused."""

import functools
import inspect
import time
from collections.abc import Callable
from typing import cast

import logbook

_REFUSALS = ("said", "error", "notice", "empty", "problem")
_POLLED = ("match", "run_match", "view")  # asked every second: written when the answer changes
_SLOW = 1.0  # seconds

Method = Callable[..., object]


def _answer(found: object) -> dict[str, object]:
    """Give what of an answer says that something was refused or went wrong."""
    if not isinstance(found, dict):
        return {}
    values = cast("dict[str, object]", found)
    told = {key: values[key] for key in _REFUSALS if values.get(key)}
    if state := values.get("state"):
        told["state"] = state
    if state in ("refused", "void"):
        told |= {key: values.get(key) for key in ("title", "lines")}
    return told


def _logged(name: str, method: Method) -> Method:
    last: list[object] = []

    @functools.wraps(method)
    def call(self: object, *given: object, **named: object) -> object:
        started = time.monotonic()
        try:
            found = method(self, *given, **named)
        except Exception as error:
            logbook.failure("door", error, call=name, given=(*given, *named.items()))
            raise
        told, took = _answer(found), time.monotonic() - started
        if name not in _POLLED or took > _SLOW or last != [told]:
            logbook.event("door", call=name, given=(*given, *named.items()), ms=round(took * 1000), **told)
        last[:] = [told]
        return found

    # pywebview reads the names of the arguments off each method, to offer it to the page.
    call.__dict__["__signature__"] = inspect.signature(method)
    return call


def logged[T: type](offered: T) -> T:
    """Wrap every method that a class offers to the page."""
    for name, method in list(cast("dict[str, object]", dict(vars(offered))).items()):
        if not name.startswith("_") and inspect.isfunction(method) and name not in ("shown_in", "page_error"):
            setattr(offered, name, _logged(name, cast("Method", method)))
    return offered
