# ===== ლექცია 36 — ავტორები და წიგნები: One-to-Many =====
# გაშვებამდე: pip install sqlalchemy psycopg2-binary; ბაზა lesson36 უნდა არსებობდეს
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

DB_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/lesson36"
engine = create_engine(DB_URL, echo=False)


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    books: Mapped[list["Book"]] = relationship(back_populates="author")

    def __repr__(self):
        return f"Author({self.name!r})"


class Book(Base):
    __tablename__ = "library_books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    year: Mapped[int] = mapped_column()
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
    author: Mapped["Author"] = relationship(back_populates="books")

    def __repr__(self):
        return f"Book({self.title!r}, {self.year})"


Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


def print_report(session):
    authors = session.scalars(select(Author).order_by(Author.name)).all()
    without_books = []
    for author in authors:
        titles = sorted(book.title for book in author.books)
        print(f"{author.name} ({len(titles)}): {titles}")
        if not titles:
            without_books.append(author.name)
    print(f"წიგნის გარეშე: {without_books}")


def books_of(session, author_name):
    stmt = (
        select(Book)
        .join(Book.author)
        .where(Author.name == author_name)
        .order_by(Book.year)
    )
    return [f"{book.title} ({book.year})" for book in session.scalars(stmt)]


with Session(engine) as session:
    amirejibi = Author(name="ჭაბუა ამირეჯიბი")
    gamsaxurdia = Author(name="კონსტანტინე გამსახურდია")
    javaxisvili = Author(name="მიხეილ ჯავახიშვილი")

    # author_id-ს ხელით არ ვწერთ — კავშირს relationship-ით ვამყარებთ
    Book(title="დათა თუთაშხია", year=1975, author=amirejibi)
    Book(title="გორა მბორგალი", year=1994, author=amirejibi)
    Book(title="მთვარის მოტაცება", year=1935, author=gamsaxurdia)
    Book(title="ჯაყოს ხიზნები", year=1925, author=gamsaxurdia)

    session.add_all([amirejibi, gamsaxurdia, javaxisvili])
    session.commit()

    print_report(session)
    print("ამირეჯიბი:", books_of(session, "ჭაბუა ამირეჯიბი"))

    # შეცდომის გასწორება — ერთი მინიჭებით
    jaqo = session.scalars(select(Book).where(Book.title == "ჯაყოს ხიზნები")).first()
    jaqo.author = session.scalars(
        select(Author).where(Author.name == "მიხეილ ჯავახიშვილი")
    ).first()
    session.commit()

    print("--- გასწორების შემდეგ ---")
    print_report(session)
