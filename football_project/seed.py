# seed.py — გუნდების და მოთამაშეების ჩაწერა (ერთხელ)
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Player, Team

with Session(engine) as session:
    dinamo_tbilisi = Team(name="დინამო თბილისი", city="თბილისი")
    torpedo_kutaisi = Team(name="ტორპედო ქუთაისი", city="ქუთაისი")
    dinamo_batumi = Team(name="დინამო ბათუმი", city="ბათუმი")

    # team_id-ს ხელით არ ვწერთ — კავშირს relationship-ით ვამყარებთ
    Player(full_name="გიორგი ბერიძე", team=dinamo_tbilisi)
    Player(full_name="ლუკა მაისურაძე", team=dinamo_tbilisi)
    Player(full_name="ნიკა კაპანაძე", team=torpedo_kutaisi)
    Player(full_name="საბა ლომიძე", team=torpedo_kutaisi)
    Player(full_name="დავით ხუციშვილი", team=dinamo_batumi)

    session.add_all([dinamo_tbilisi, torpedo_kutaisi, dinamo_batumi])
    session.commit()

    for team in session.scalars(select(Team).order_by(Team.name)):
        names = sorted(player.full_name for player in team.players)
        print(f"{team.name} ({team.city}): {names}")
