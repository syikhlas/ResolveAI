"""ResolveAI's local ticket API. Use synthetic data only."""
import sqlite3
from contextlib import closing
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field


class TicketInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    subject: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=5000)
    status: Literal["open", "in_progress", "closed"] = "open"


class Ticket(TicketInput):
    id: int


def create_app(database: str = "resolveai.db") -> FastAPI:
    api = FastAPI(title="ResolveAI", version="0.1.0")

    def connect():
        db = sqlite3.connect(database)
        db.row_factory = sqlite3.Row
        return db

    with closing(connect()) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL, description TEXT NOT NULL, status TEXT NOT NULL
        )""")

    def fetch(db, ticket_id):
        row = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Ticket not found")
        return dict(row)

    @api.get("/health")
    def health():
        return {"status": "ok"}

    @api.post("/tickets", status_code=201)
    def create(ticket: TicketInput) -> Ticket:
        with closing(connect()) as db, db:
            result = db.execute(
                "INSERT INTO tickets(subject,description,status) VALUES(?,?,?)",
                (ticket.subject, ticket.description, ticket.status),
            )
            return Ticket(**fetch(db, result.lastrowid))

    @api.get("/tickets")
    def list_tickets(limit: int = Query(25, ge=1, le=100),
                     offset: int = Query(0, ge=0)) -> list[Ticket]:
        with closing(connect()) as db:
            rows = db.execute("SELECT * FROM tickets ORDER BY id DESC LIMIT ? OFFSET ?",
                              (limit, offset))
            return [Ticket(**dict(row)) for row in rows]

    @api.get("/tickets/{ticket_id}")
    def get(ticket_id: int) -> Ticket:
        with closing(connect()) as db:
            return Ticket(**fetch(db, ticket_id))

    @api.put("/tickets/{ticket_id}")
    def replace(ticket_id: int, ticket: TicketInput) -> Ticket:
        with closing(connect()) as db, db:
            db.execute("UPDATE tickets SET subject=?, description=?, status=? WHERE id=?",
                       (ticket.subject, ticket.description, ticket.status, ticket_id))
            return Ticket(**fetch(db, ticket_id))

    @api.delete("/tickets/{ticket_id}", status_code=204)
    def delete(ticket_id: int) -> Response:
        with closing(connect()) as db, db:
            if not db.execute("DELETE FROM tickets WHERE id=?", (ticket_id,)).rowcount:
                raise HTTPException(404, "Ticket not found")
        return Response(status_code=204)

    return api
