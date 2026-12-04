import os
from datetime import datetime
from sqlalchemy import create_engine, event
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy.orm import sessionmaker

from src.infrastructure.database.models import AuditLog


def make_engine(url: str | None = None):
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    database_url = url or os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set. Copy .env.example to .env and configure MySQL.")
    return create_engine(database_url, pool_pre_ping=True, hide_parameters=True)


def make_session_factory(engine=None):
    factory = sessionmaker(bind=engine or make_engine(), expire_on_commit=False)

    @event.listens_for(factory, "before_flush")
    def audit_changes(session, _, __):
        actor = session.info.get("actor")
        if not actor:
            return
        now = datetime.now().replace(microsecond=0)
        changes = (
            ("add", list(session.new)),
            ("update", [row for row in session.dirty if session.is_modified(row)]),
            ("delete", list(session.deleted)),
        )
        for action, rows in changes:
            session.add_all(AuditLog(actor=actor, action=action, entity=row.__tablename__, created_at=now)
                            for row in rows if not isinstance(row, AuditLog))

    return factory
