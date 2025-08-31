from sqlmodel import create_engine

# PostgreSQL connection string example
DATABASE_URL = "postgresql://postgres:1234@localhost:5432/postgres"

engine = create_engine(DATABASE_URL, echo=True)

def get_engine():
    return engine