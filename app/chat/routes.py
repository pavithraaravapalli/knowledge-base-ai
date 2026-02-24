from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import ChatSession, ChatMessage
from app.services.rag import retrieve_relevant_chunks
from app.services.ollama import generate_response

chat = Blueprint('chat', __name__)


@chat.route('/chat')
@login_required
def chat_home():
    sessions = ChatSession.query.filter_by(user_id=current_user.id)\
                                .order_by(ChatSession.created_at.desc()).all()
    return render_template('chat.html', sessions=sessions, active_session=None, messages=[])


@chat.route('/chat/new', methods=['POST'])
@login_required
def new_session():
    session = ChatSession(
        user_id=current_user.id,
        title='New Chat'
    )
    db.session.add(session)
    db.session.commit()
    return redirect(url_for('chat.session_view', session_id=session.id))


@chat.route('/chat/<int:session_id>')
@login_required
def session_view(session_id):
    active_session = ChatSession.query.filter_by(
        id=session_id, user_id=current_user.id
    ).first_or_404()

    sessions  = ChatSession.query.filter_by(user_id=current_user.id)\
                                 .order_by(ChatSession.created_at.desc()).all()
    messages  = ChatMessage.query.filter_by(session_id=session_id)\
                                 .order_by(ChatMessage.created_at.asc()).all()

    return render_template('chat.html',
                           sessions=sessions,
                           active_session=active_session,
                           messages=messages)


@chat.route('/chat/<int:session_id>/ask', methods=['POST'])
@login_required
def ask(session_id):
    active_session = ChatSession.query.filter_by(
        id=session_id, user_id=current_user.id
    ).first_or_404()

    data  = request.get_json()
    query = data.get('query', '').strip()

    if not query:
        return jsonify({'error': 'Empty query'}), 400

    # Save user message
    user_msg = ChatMessage(
        session_id=session_id,
        role='user',
        content=query
    )
    db.session.add(user_msg)
    db.session.commit()

    # Update session title from first message
    if active_session.title == 'New Chat':
        active_session.title = query[:50]
        db.session.commit()

    try:
        # RAG: retrieve relevant chunks
        context = retrieve_relevant_chunks(query, current_user.id)

        # Get chat history
        history = ChatMessage.query.filter_by(session_id=session_id)\
                                   .order_by(ChatMessage.created_at.asc()).all()

        # Generate response
        answer = generate_response(query, context, history)

    except Exception as e:
        answer = f"Sorry, I encountered an error: {str(e)}"

    # Save assistant message
    assistant_msg = ChatMessage(
        session_id=session_id,
        role='assistant',
        content=answer
    )
    db.session.add(assistant_msg)
    db.session.commit()

    return jsonify({'answer': answer})


@chat.route('/chat/<int:session_id>/delete', methods=['POST'])
@login_required
def delete_session(session_id):
    session = ChatSession.query.filter_by(
        id=session_id, user_id=current_user.id
    ).first_or_404()
    db.session.delete(session)
    db.session.commit()
    flash('Chat session deleted.', 'info')
    return redirect(url_for('chat.chat_home'))
@chat.route('/chat/search')
@login_required
def search():
    query = request.args.get('q', '').strip()
    results = []

    if query:
        # Search messages containing the query
        matched_messages = ChatMessage.query.join(ChatSession).filter(
            ChatSession.user_id == current_user.id,
            ChatMessage.content.ilike(f'%{query}%')
        ).order_by(ChatMessage.created_at.desc()).limit(20).all()

        # Group by session
        sessions_seen = {}
        for msg in matched_messages:
            sid = msg.session_id
            if sid not in sessions_seen:
                sessions_seen[sid] = {
                    'session': msg.session,
                    'messages': []
                }
            sessions_seen[sid]['messages'].append(msg)

        results = list(sessions_seen.values())

    return render_template('search.html', results=results, query=query)