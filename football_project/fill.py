# fill.py — ახალი სვეტების შევსება ORM-ით
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Player, Team

with Session(engine) as session:
    founded_by_team = {
        "დინამო თბილისი": 1925,
        "ტორპედო ქუთაისი": 1946,
        "დინამო ბათუმი": 1923,
    }
    for name, founded in founded_by_team.items():
        team = session.scalars(select(Team).where(Team.name == name)).first()
        team.founded = founded

    player_data = {
        "გიორგი ბერიძე": (1, "მეკარე"),
        "ლუკა მაისურაძე": (9, "თავდამსხმელი"),
        "ნიკა კაპანაძე": (4, "მცველი"),
        "საბა ლომიძე": (8, "ნახევარმცველი"),
        "დავით ხუციშვილი": (10, "თავდამსხმელი"),
    }
    for name, (number, position) in player_data.items():
        player = session.scalars(select(Player).where(Player.full_name == name)).first()
        player.number = number
        player.position = position

    session.commit()
