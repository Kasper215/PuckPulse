from uuid import uuid4

from sqlalchemy import delete, select

from src.infrastructure.database.models import Contract, Match, MatchParticipant, Player, Team, TeamPlayer


class CompetitionService:
    def __init__(self, sessions):
        self.sessions = sessions

    def add_player(self, name, age, position, number):
        name = name.strip()
        if not name or len(name) > 160 or not 1 <= age <= 120 or not 0 <= number <= 99:
            raise ValueError("Проверьте имя, возраст и игровой номер.")
        with self.sessions.begin() as session:
            player = Player(player_id=uuid4().hex, full_name=name, age=age,
                            position=position, number=number)
            session.add(player)
        return player.player_id

    def add_team(self, name):
        name = name.strip()
        if not name or len(name) > 120:
            raise ValueError("Введите название команды до 120 символов.")
        with self.sessions.begin() as session:
            team = Team(team_id=uuid4().hex, name=name)
            session.add(team)
        return team.team_id

    def add_to_roster(self, team_id, player_id):
        with self.sessions.begin() as session:
            if not session.get(Team, team_id) or not session.get(Player, player_id):
                raise ValueError("Выберите существующую команду и игрока.")
            if not session.get(TeamPlayer, (team_id, player_id)):
                session.add(TeamPlayer(team_id=team_id, player_id=player_id))

    def add_match(self, day, home, away, home_score, away_score, location, participants, match_id=None):
        if not home or not away or home == away:
            raise ValueError("Выберите две разные команды.")
        location = location.strip()
        if min(home_score, away_score) < 0 or len(location) > 120:
            raise ValueError("Проверьте счёт и место матча.")
        updating = match_id is not None
        match_id = match_id or uuid4().hex
        with self.sessions.begin() as session:
            eligible = set(session.scalars(select(TeamPlayer.player_id).where(
                TeamPlayer.team_id.in_((home, away))
            )))
            selected = set(participants)
            if selected - eligible:
                raise ValueError("Участники должны входить в состав одной из команд.")
            match = session.get(Match, match_id, with_for_update=True) if updating else Match(match_id=match_id)
            if match is None:
                raise ValueError("Матч не найден.")
            match.date, match.home_team_id, match.away_team_id = day, home, away
            match.home_score, match.away_score, match.location = home_score, away_score, location
            session.add(match)
            if updating:
                session.execute(delete(MatchParticipant).where(MatchParticipant.match_id == match_id))
            session.flush()
            session.add_all(MatchParticipant(match_id=match_id, player_id=player_id)
                            for player_id in selected)
        return match_id

    def snapshot(self):
        with self.sessions() as session:
            return (
                list(session.scalars(select(Player).order_by(Player.full_name))),
                list(session.scalars(select(Team).order_by(Team.name))),
                list(session.scalars(select(TeamPlayer))),
                list(session.scalars(select(Match).order_by(Match.date.desc()))),
            )

    def add_contract(self, player_id, starts_on, ends_on):
        if starts_on > ends_on:
            raise ValueError("Дата окончания должна быть не раньше даты начала.")
        with self.sessions.begin() as session:
            if not player_id or not session.get(Player, player_id):
                raise ValueError("Выберите игрока.")
            session.add(Contract(player_id=player_id, starts_on=starts_on, ends_on=ends_on))

    def contracts(self):
        with self.sessions() as session:
            return list(session.scalars(select(Contract).order_by(Contract.ends_on, Contract.contract_id)))


    def match_players(self, match_id):
        with self.sessions() as session:
            return set(session.scalars(select(MatchParticipant.player_id).where(
                MatchParticipant.match_id == match_id
            )))
