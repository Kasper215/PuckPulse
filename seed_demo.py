"""Load a repeatable demonstration dataset into an initialized PuckPulse database."""
from datetime import date, datetime, timedelta

from secrets import token_bytes, token_urlsafe

from sqlalchemy import select

from src.application.services.club_operations import ClubOperations

from src.infrastructure.database.connection import make_session_factory
from src.infrastructure.database.models import (
    AuditLog, Coach, Contract, EquipmentIssue, Match, MatchParticipant,
    Player, PlayerProfile, Team, TeamPlayer, User, WarehouseItem,
)

TEAMS = ("Север", "Ледокол", "Полярные волки", "Метеор",
         "Айсберг", "Сокол", "Норд", "Вымпел", "Арктика", "Буран")
FIRST_NAMES = ("Алексей", "Иван", "Михаил", "Артём", "Илья", "Даниил", "Егор", "Максим")
LAST_NAMES = ("Волков", "Соколов", "Орлов", "Белов", "Морозов", "Кузнецов",
              "Павлов", "Никитин", "Фёдоров", "Романов", "Громов", "Власов")


def seed(sessions):
    with sessions.begin() as session:
        for i, name in enumerate(TEAMS):
            key = f"demo-team-{i}"
            coach_id = f"demo-coach-{i}"
            if not session.get(Coach, coach_id):
                session.add(Coach(coach_id=coach_id, full_name=f"{FIRST_NAMES[i % len(FIRST_NAMES)]} {LAST_NAMES[(i + 8) % len(LAST_NAMES)]}",
                                  age=38 + i * 3, experience_years=8 + i,
                                  qualification="Тренер команды", phone=""))
                session.flush()
            if not session.get(Team, key):
                session.add(Team(team_id=key, name=name, head_coach_id=coach_id))
        for i in range(24):
            key = f"demo-player-{i:02}"
            if not session.get(Player, key):
                session.add(Player(
                    player_id=key, full_name=f"{FIRST_NAMES[i % 8]} {LAST_NAMES[i // 2]}",
                    age=19 + i % 14, number=i + 10,
                    position=("Вратарь", "Защитник", "Защитник", "Нападающий", "Нападающий", "Нападающий")[i % 6],
                ))
        session.flush()

        for i in range(24):
            player_id = f"demo-player-{i:02}"
            if not session.get(PlayerProfile, player_id):
                session.add(PlayerProfile(
                    player_id=player_id,
                    biography=f"Учебная карточка игрока № {i + 1}.",
                ))
        for i in range(10):
            username = f"demo-coach-account-{i+1:02}"
            if session.get(User, username) is None:
                salt = token_bytes(16)
                digest = ClubOperations.digest(token_urlsafe(32), salt)
                session.add(User(username=username, role="coach", password_hash=f"{salt.hex()}:{digest}"))
                session.add(AuditLog(actor="seed_demo", action="add", entity="users",
                                     created_at=datetime.now().replace(microsecond=0)))

        for i in range(24):
            player_id, team_id = f"demo-player-{i:02}", f"demo-team-{i // 6}"
            if not session.get(TeamPlayer, (team_id, player_id)):
                session.add(TeamPlayer(team_id=team_id, player_id=player_id))
            starts = date(2026, 8, 1)
            ends = date(2027 + i % 3, 5, 31)
            exists = session.scalar(select(Contract.contract_id).where(
                Contract.player_id == player_id, Contract.starts_on == starts, Contract.ends_on == ends
            ))
            if exists is None:
                session.add(Contract(player_id=player_id, starts_on=starts, ends_on=ends))

        for i in range(4, len(TEAMS)):
            for offset in range(2):
                key = (f"demo-team-{i}", f"demo-player-{(i * 2 + offset) % 24:02}")
                if not session.get(TeamPlayer, key):
                    session.add(TeamPlayer(team_id=key[0], player_id=key[1]))

        for i in range(12):
            home = i % 4
            away = (home + 1 + i // 4) % 4
            key = f"demo-match-{i:02}"
            if not session.get(Match, key):
                session.add(Match(
                    match_id=key, date=date(2026, 9, 5) + timedelta(days=7 * i),
                    home_team_id=f"demo-team-{home}", away_team_id=f"demo-team-{away}",
                    home_score=1 + i % 5, away_score=(i * 3) % 6, location="Ледовая арена",
                ))
                session.flush()
                session.add_all(
                    MatchParticipant(match_id=key, player_id=f"demo-player-{team * 6 + slot:02}")
                    for team in (home, away) for slot in range(6)
                )

        for i, name in enumerate(("Коньки", "Клюшка", "Шлем", "Перчатки", "Щитки", "Нагрудник",
                                  "Налокотники", "Краги", "Визор", "Защита шеи")):
            item = session.scalar(select(WarehouseItem).where(WarehouseItem.name == name))
            if item is None:
                item = WarehouseItem(name=name, quantity=18 + i * 2)
                session.add(item)
                session.flush()
            issued_at = datetime(2026, 9, 1 + i, 10)
            player_id = f"demo-player-{i:02}"
            exists = session.scalar(select(EquipmentIssue.issue_id).where(
                EquipmentIssue.item_id == item.item_id, EquipmentIssue.player_id == player_id,
                EquipmentIssue.issue_date == issued_at,
            ))
            if exists is None:
                session.add(EquipmentIssue(item_id=item.item_id, player_id=player_id,
                                           issue_date=issued_at))


if __name__ == "__main__":
    seed(make_session_factory())
    print("Demo dataset ready.")
