from app import db
from flask_login import UserMixin
from datetime import datetime
import json

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    documents     = db.relationship('Document', backref='owner', lazy=True, cascade='all, delete-orphan')
    chat_sessions = db.relationship('ChatSession', backref='owner', lazy=True, cascade='all, delete-orphan')


class Document(db.Model):
    __tablename__ = 'documents'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    filename   = db.Column(db.String(256), nullable=False)
    file_path  = db.Column(db.String(512), nullable=False)
    status     = db.Column(db.String(20), default='processing')  # processing / ready / failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    chunks = db.relationship('DocumentChunk', backref='document', lazy=True, cascade='all, delete-orphan')


class DocumentChunk(db.Model):
    __tablename__ = 'document_chunks'
    id          = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content     = db.Column(db.Text, nullable=False)
    embedding   = db.Column(db.Text, nullable=False)   # stored as JSON string
    chunk_index = db.Column(db.Integer, nullable=False)

    def set_embedding(self, vector):
        self.embedding = json.dumps(vector)

    def get_embedding(self):
        return json.loads(self.embedding)


class ChatSession(db.Model):
    __tablename__ = 'chat_sessions'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title      = db.Column(db.String(200), default='New Chat')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    messages = db.relationship('ChatMessage', backref='session', lazy=True, cascade='all, delete-orphan')


class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    id         = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    role       = db.Column(db.String(10), nullable=False)   # 'user' or 'assistant'
    content    = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)