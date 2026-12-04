import unittest
from datetime import date

from sqlalchemy import event, select

from src.application.services.competition_service import CompetitionService
from src.infrastructure.database.connection import make_engine, make_session_factory
from src.infrastructure.database.models import Base, MatchParticipant


class CompetitionTests(unittest.TestCase):
    def setUp(self):
        engine = make_engine("sqlite://")
        self.addCleanup(engine.dispose)

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")

        Base.metadata.create_all(engine)
        self.sessions = make_session_factory(engine)
        self.service = CompetitionService(self.sessions)
        self.player = self.service.add_player("Иван Иванов", 20, "Вратарь", 1)
        self.home = self.service.add_team("Легенды")
        self.away = self.service.add_team("Витязь")

    def test_roster_and_match(self):
        self.service.add_to_roster(self.home, self.player)
        self.service.add_to_roster(self.home, self.player)
        match = self.service.add_match(date.today(), self.home, self.away, 2, 1, "Арена",
                                       [self.player, self.player])
        players, teams, roster, matches = self.service.snapshot()
        self.assertEqual((len(players), len(teams), len(roster), len(matches)), (1, 2, 1, 1))
        self.assertEqual(matches[0].home_team_id, self.home)
        with self.sessions() as session:
            participant = session.scalars(select(MatchParticipant)).one()
            self.assertEqual((participant.match_id, participant.player_id), (match, self.player))

    def test_reject_ineligible_player(self):
        with self.assertRaises(ValueError):
            self.service.add_match(date.today(), self.home, self.away, 0, 0, "", [self.player])
        self.assertEqual(self.service.snapshot()[3], [])

    def test_reject_same_team(self):
        with self.assertRaises(ValueError):
            self.service.add_match(date.today(), self.home, self.home, 0, 0, "", [])
        self.assertEqual(self.service.snapshot()[3], [])

    def test_contract_history_and_invalid_dates(self):
        start = date(2026, 1, 1)
        end = date(2026, 12, 31)
        self.service.add_contract(self.player, start, end)
        self.service.add_contract(self.player, date(2027, 1, 1), date(2027, 12, 31))
        with self.assertRaises(ValueError):
            self.service.add_contract(self.player, end, start)
        self.assertEqual([contract.ends_on.year for contract in self.service.contracts()], [2026, 2027])
