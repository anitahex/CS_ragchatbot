# from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker
# import os
# from datetime import datetime
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()

# print("Initializing database engine")

# # Database configuration
# DATABASE_URL = os.getenv(
#     "DATABASE_URL",
#     "postgresql://user:password@localhost/rag_chatbot"
# )

# print(f"Connecting to database: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else 'local'}")

# engine = create_engine(DATABASE_URL)
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base = declarative_base()


# # ============ Database Models ============

# class ChatHistory(Base):
#     """Store all chat interactions and lead flags"""
#     __tablename__ = "chat_history"
    
#     id = Column(Integer, primary_key=True, index=True)
#     session_id = Column(String, index=True)
#     query = Column(Text)
#     response = Column(Text)
#     lead_flag = Column(Boolean, default=False)
#     created_at = Column(DateTime, default=datetime.utcnow, index=True)

#     def __repr__(self):
#         return f"<ChatHistory(session_id={self.session_id}, lead_flag={self.lead_flag})>"


# class Lead(Base):
#     """Store detected leads with their queries"""
#     __tablename__ = "leads"
    
#     id = Column(Integer, primary_key=True, index=True)
#     session_id = Column(String, index=True)
#     query = Column(Text)
#     created_at = Column(DateTime, default=datetime.utcnow, index=True)

#     def __repr__(self):
#         return f"<Lead(session_id={self.session_id})>"


# # ============ Database Initialization ============

# def init_db():
#     """Auto-create all database tables"""
#     try:
#         Base.metadata.create_all(bind=engine)
#         print(" Database tables created/verified successfully")
#     except Exception as e:
#         print(f" Database initialization error: {e}")
#         raise


# # ============ Database Session Management ============

# def get_db():
#     """Get database session"""
#     db = SessionLocal()
#     try:
#         yield db
#     except Exception as e:
#         print(f"Database session error: {e}")
#         db.rollback()
#         raise
#     finally:
#         db.close()


# # ============ Database Operations ============

# def store_chat_history(session_id: str, query: str, response: str, lead_flag: bool):
#     """Store chat history to database"""
#     db = SessionLocal()
#     try:
#         chat = ChatHistory(
#             session_id=session_id,
#             query=query,
#             response=response,
#             lead_flag=lead_flag
#         )
#         db.add(chat)
        
#         db.commit()
#         db.refresh(chat)
#         print(f" Chat history stored for session {session_id}")
#         return chat
#     except Exception as e:
#         print(f" Error storing chat history: {e}")
#         db.rollback()
#         raise
#     finally:
#         db.close()


# def store_lead(session_id: str, query: str):
#     """Store detected lead to database"""
#     db = SessionLocal()
#     try:
#         lead = Lead(
#             session_id=session_id,
#             query=query
#         )
#         db.add(lead)
#         db.commit()
#         db.refresh(lead)
#         print(f" Lead stored for session {session_id}")
#         return lead
#     except Exception as e:
#         print(f"✗ Error storing lead: {e}")
#         db.rollback()
#         raise
#     finally:
#         db.close()


# def get_chat_history(session_id: str):
#     """Retrieve chat history for a session"""
#     db = SessionLocal()
#     try:
#         chats = db.query(ChatHistory).filter(
#             ChatHistory.session_id == session_id
#         ).order_by(ChatHistory.created_at.desc()).all()
#         print(f"✓ Retrieved {len(chats)} chat records for session {session_id}")
#         return chats
#     except Exception as e:
#         print(f"✗ Error retrieving chat history: {e}")
#         return []
#     finally:
#         db.close()


# def get_leads():
#     """Retrieve all leads"""
#     db = SessionLocal()
#     try:
#         leads = db.query(Lead).order_by(Lead.created_at.desc()).all()
#         print(f"✓ Retrieved {len(leads)} leads from database")
#         return leads
#     except Exception as e:
#         print(f"✗ Error retrieving leads: {e}")
#         return []
#     finally:
#         db.close()

import os
import csv
import psycopg2
from psycopg2.extras import DictCursor
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("Initializing database connection")

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost/rag_chatbot"
)
LEADS_CSV_PATH = os.getenv("LEADS_CSV_PATH", "leads/leads.csv")

print(f"Connecting to database: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else 'local'}")


# ============ Database Session Management ============

def get_db_connection():
    """Get a raw database connection"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        raise


# ============ Database Initialization ============

def init_db():
    """Auto-create all database tables and indexes using raw SQL"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Create ChatHistory table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id SERIAL PRIMARY KEY,
                    session_id VARCHAR NOT NULL,
                    query TEXT,
                    response TEXT,
                    lead_flag BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_chat_history_session_id ON chat_history(session_id);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_chat_history_created_at ON chat_history(created_at);")

            # Create Leads table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS leads (
                    id SERIAL PRIMARY KEY,
                    session_id VARCHAR NOT NULL,
                    query TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_leads_session_id ON leads(session_id);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads(created_at);")
            
        conn.commit()
        print("Database tables created/verified successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


# ============ Database Operations ============

def append_lead_to_csv(session_id: str, query: str, created_at):
    """Append detected lead to CSV for easy review outside the database."""
    os.makedirs(os.path.dirname(LEADS_CSV_PATH), exist_ok=True)

    file_exists = os.path.exists(LEADS_CSV_PATH)
    file_is_empty = (not file_exists) or os.path.getsize(LEADS_CSV_PATH) == 0

    if hasattr(created_at, "isoformat"):
        created_at = created_at.isoformat(sep=" ")

    with open(LEADS_CSV_PATH, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["session_id", "query", "created_at"]
        )

        if file_is_empty:
            writer.writeheader()

        writer.writerow({
            "session_id": session_id,
            "query": query,
            "created_at": created_at
        })


def store_chat_history(session_id: str, query: str, response: str, lead_flag: bool = False):
    """Store chat history to database"""
    conn = get_db_connection()
    try:
        # Using DictCursor so we can return the inserted row as a dictionary
        with conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute("""
                INSERT INTO chat_history (session_id, query, response, lead_flag, created_at)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING *;
            """, (session_id, query, response, lead_flag, datetime.utcnow()))
            
            chat = cur.fetchone()
            conn.commit()
            print(f"Chat history stored for session {session_id}")
            return dict(chat) if chat else None
    except Exception as e:
        print(f"Error storing chat history: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def store_lead(session_id: str, query: str):
    """Store detected lead to database and CSV."""
    conn = get_db_connection()
    try:
        created_at = datetime.utcnow()

        with conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute("""
                INSERT INTO leads (session_id, query, created_at)
                VALUES (%s, %s, %s)
                RETURNING *;
            """, (session_id, query, created_at))
            
            lead = cur.fetchone()
            conn.commit()
            append_lead_to_csv(session_id, query, created_at)
            print(f"Lead stored for session {session_id}")
            return dict(lead) if lead else None
    except Exception as e:
        print(f"Error storing lead: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def get_chat_history(session_id: str):
    """Retrieve chat history for a session"""
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute("""
                SELECT * FROM chat_history
                WHERE session_id = %s
                ORDER BY created_at DESC;
            """, (session_id,))
            
            chats = cur.fetchall()
            print(f"Retrieved {len(chats)} chat records for session {session_id}")
            return [dict(row) for row in chats]
    except Exception as e:
        print(f"Error retrieving chat history: {e}")
        return []
    finally:
        conn.close()


def get_leads():
    """Retrieve all leads"""
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=DictCursor) as cur:
            cur.execute("""
                SELECT * FROM leads
                ORDER BY created_at DESC;
            """)
            
            leads = cur.fetchall()
            print(f"Retrieved {len(leads)} leads from database")
            return [dict(row) for row in leads]
    except Exception as e:
        print(f"Error retrieving leads: {e}")
        return []
    finally:
        conn.close()
