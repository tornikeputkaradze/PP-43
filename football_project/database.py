# database.py — ბაზასთან კავშირი ყველა სკრიპტისთვის
from sqlalchemy import create_engine

DB_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/lesson37_hw"
engine = create_engine(DB_URL)
