from sqlmodel import SQLModel, create_engine, Session

# SQLite database αρχείο
DATABASE_URL = "sqlite:///./hero_api.db"

engine = create_engine(DATABASE_URL, echo=True)


def create_db_and_tables():
    """Δημιουργεί τους πίνακες στη βάση"""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Dependency — παρέχει session σε κάθε endpoint"""
    with Session(engine) as session:
        yield session