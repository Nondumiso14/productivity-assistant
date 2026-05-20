from agents import SQLiteSession

def get_session(user_id: str) -> SQLiteSession:
    return SQLiteSession(user_id)