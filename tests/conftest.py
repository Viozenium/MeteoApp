"""Fixture e stub condivisi dai test.

I widget Tk reali non vengono usati: ogni test lavora su semplici stub che
espongono solo l'interfaccia usata da ui.controller (config/insert/delete/...),
così i test girano senza bisogno di un display.
"""

import threading

import pytest

from ui.widgets import AppWidgets


class FakeVar:
    def __init__(self, value=""):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


class FakeLabel:
    def __init__(self):
        self.text = None

    def config(self, text=None, **kwargs):
        if text is not None:
            self.text = text


class FakeListbox:
    def __init__(self):
        self.items = []
        self._selection = ()

    def delete(self, start, end=None):
        self.items = []

    def insert(self, index, value):
        self.items.append(value)

    def curselection(self):
        return self._selection


class FakeTree:
    def __init__(self):
        self.rows = []

    def get_children(self):
        return list(range(len(self.rows)))

    def delete(self, row_id):
        pass

    def insert(self, parent, index, values):
        self.rows.append(values)


class FakeMaster:
    """Simula .after() eseguendo subito il callback, come farebbe l'event loop di Tk."""

    def after(self, delay, callback):
        callback()


@pytest.fixture
def fake_widgets():
    return AppWidgets(
        theme_buttons={},
        search_var=FakeVar(),
        results_list=FakeListbox(),
        city_label=FakeLabel(),
        temp_label=FakeLabel(),
        detail_label=FakeLabel(),
        hourly_tree=FakeTree(),
        daily_tree=FakeTree(),
        status_var=FakeVar("Pronto."),
        status_label=FakeLabel(),
    )


@pytest.fixture
def fake_master():
    return FakeMaster()


@pytest.fixture(autouse=True)
def synchronous_threads(monkeypatch):
    """Esegue i thread creati da ui.controller in modo sincrono, per rendere
    deterministico il flusso ricerca/caricamento senza vera concorrenza."""

    class ImmediateThread:
        def __init__(self, target=None, daemon=None, **kwargs):
            self._target = target

        def start(self):
            self._target()

    monkeypatch.setattr(threading, "Thread", ImmediateThread)
