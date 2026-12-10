"""Persistência do ledger, isolada da regra de negócio.

O adaptador de produção usa PostgreSQL. SQLite não é usado nem como banco
de desenvolvimento; os testes usam o repositório em memória como test double.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Callable

from .ledger_types import EntryRecord


class Repository(ABC):
    @abstractmethod
    def save(self, entry: EntryRecord) -> EntryRecord: ...

    @abstractmethod
    def get(self, entry_id: int) -> EntryRecord: ...

    @abstractmethod
    def list_for_month(self, month: date) -> list[EntryRecord]: ...

    @abstractmethod
    def update(self, entry: EntryRecord) -> EntryRecord: ...


class InMemoryRepository(Repository):
    """Test double determinístico; não é o adaptador de produção."""

    def __init__(self) -> None:
        self._entries: dict[int, EntryRecord] = {}
        self._next_id = 1

    def save(self, entry: EntryRecord) -> EntryRecord:
        saved = replace(entry, id=self._next_id)
        self._entries[self._next_id] = saved
        self._next_id += 1
        return saved

    def get(self, entry_id: int) -> EntryRecord:
        try:
            return self._entries[entry_id]
        except KeyError as exc:
            raise KeyError(f"Entrada {entry_id} não encontrada") from exc

    def list_for_month(self, month: date) -> list[EntryRecord]:
        return [entry for entry in self._entries.values() if entry.occurred_on.year == month.year and entry.occurred_on.month == month.month]

    def update(self, entry: EntryRecord) -> EntryRecord:
        if entry.id not in self._entries:
            raise KeyError(f"Entrada {entry.id} não encontrada")
        self._entries[entry.id] = entry
        return entry


class PostgresRepository(Repository):
    """Repository PostgreSQL, criado com uma factory de conexão psycopg."""

    def __init__(self, connection_factory: Callable[[], object]) -> None:
        self._connection_factory = connection_factory

    def save(self, entry: EntryRecord) -> EntryRecord:
        with self._connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO ledger_entries
                    (description, amount, benefit, occurred_on, reversed)
                    VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                    (entry.description, entry.amount, entry.benefit, entry.occurred_on, entry.reversed),
                )
                entry_id = cursor.fetchone()[0]
        return replace(entry, id=entry_id)

    def get(self, entry_id: int) -> EntryRecord:
        with self._connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id, description, amount, benefit, occurred_on, reversed FROM ledger_entries WHERE id = %s", (entry_id,))
                row = cursor.fetchone()
        if row is None:
            raise KeyError(f"Entrada {entry_id} não encontrada")
        return EntryRecord(*row)

    def list_for_month(self, month: date) -> list[EntryRecord]:
        with self._connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id, description, amount, benefit, occurred_on, reversed FROM ledger_entries WHERE date_trunc('month', occurred_on) = date_trunc('month', %s::date) ORDER BY id", (month,))
                return [EntryRecord(*row) for row in cursor.fetchall()]

    def update(self, entry: EntryRecord) -> EntryRecord:
        with self._connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute("UPDATE ledger_entries SET reversed = %s WHERE id = %s", (entry.reversed, entry.id))
        return entry
