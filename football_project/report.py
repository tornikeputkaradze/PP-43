# report.py — ანგარიში: ცარიელი მნიშვნელობა იბეჭდება როგორც ?
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Team


def print_report(session):
    for team in session.scalars(select(Team).order_by(Team.name)):
        founded = team.founded if team.founded is not None else "?"
        print(f"{team.name} ({team.city}, {founded})")
        for player in sorted(team.players, key=lambda p: p.full_name):
            number = player.number if player.number is not None else "?"
            position = player.position if player.position is not None else "?"
            print(f"  #{number} {player.full_name} — {position}")


with Session(engine) as session:
    print_report(session)
