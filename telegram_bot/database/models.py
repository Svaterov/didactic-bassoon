from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    is_banned = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)

class GroupMessage(Base):
    __tablename__ = 'group_messages'
    
    id = Column(Integer, primary_key=True)
    message_id = Column(Integer, nullable=False)
    user_id = Column(Integer, nullable=False)
    content = Column(Text)
    has_profanity = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

class ChannelPost(Base):
    __tablename__ = 'channel_posts'
    
    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, nullable=False)
    content = Column(Text)
    post_type = Column(String(50))
    timestamp = Column(DateTime, default=datetime.utcnow)