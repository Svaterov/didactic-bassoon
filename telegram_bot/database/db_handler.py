from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base, User, GroupMessage, ChannelPost
from config import Config
import logging

logger = logging.getLogger(__name__)

class DatabaseHandler:
    def __init__(self):
        self.engine = create_engine(Config.DATABASE_URL)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def get_session(self):
        return self.Session()
    
    def add_user(self, user_id, username=None, first_name=None, last_name=None):
        try:
            session = self.get_session()
            user = session.query(User).filter_by(user_id=user_id).first()
            if not user:
                user = User(
                    user_id=user_id,
                    username=username,
                    first_name=first_name,
                    last_name=last_name
                )
                session.add(user)
                session.commit()
                logger.info(f"Added new user: {user_id}")
            return user
        except Exception as e:
            logger.error(f"Error adding user: {e}")
            session.rollback()
            return None
        finally:
            session.close()
    
    def log_group_message(self, message_id, user_id, content, has_profanity=False):
        try:
            session = self.get_session()
            message = GroupMessage(
                message_id=message_id,
                user_id=user_id,
                content=content,
                has_profanity=has_profanity
            )
            session.add(message)
            session.commit()
        except Exception as e:
            logger.error(f"Error logging group message: {e}")
            session.rollback()
        finally:
            session.close()