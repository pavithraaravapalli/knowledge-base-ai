import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app,jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import Document
from app.services.rag import process_document
from app.services.rag import extract_text
from app.services.ollama import summarize_document

documents = Blueprint('documents', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@documents.route('/dashboard')
@login_required
def dashboard():
    user_docs = Document.query.filter_by(user_id=current_user.id)\
                              .order_by(Document.created_at.desc()).all()
    return render_template('dashboard.html', documents=user_docs)


@documents.route('/documents/upload', methods=['POST'])
@login_required
def upload():
    if 'file' not in request.files:
        flash('No file selected.', 'danger')
        return redirect(url_for('documents.dashboard'))

    file = request.files['file']

    if file.filename == '':
        flash('No file selected.', 'danger')
        return redirect(url_for('documents.dashboard'))

    if not allowed_file(file.filename):
        flash('Only PDF and TXT files are allowed.', 'danger')
        return redirect(url_for('documents.dashboard'))

    filename  = secure_filename(file.filename)
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{current_user.id}_{filename}")
    file.save(file_path)

    # Save document record
    doc = Document(
        user_id=current_user.id,
        filename=filename,
        file_path=file_path,
        status='processing'
    )
    db.session.add(doc)
    db.session.commit()

    # Process (embed) the document
    process_document(doc.id, current_user.id)

    flash(f'"{filename}" uploaded and processed successfully!', 'success')
    return redirect(url_for('documents.dashboard'))


@documents.route('/documents/delete/<int:doc_id>', methods=['POST'])
@login_required
def delete(doc_id):
    doc = Document.query.filter_by(id=doc_id, user_id=current_user.id).first_or_404()

    # Delete file from disk
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)

    db.session.delete(doc)
    db.session.commit()

    flash(f'"{doc.filename}" deleted.', 'info')
    return redirect(url_for('documents.dashboard'))
@documents.route('/documents/summarize/<int:doc_id>', methods=['POST'])
@login_required
def summarize(doc_id):
    doc = Document.query.filter_by(id=doc_id, user_id=current_user.id).first_or_404()

    if doc.status != 'ready':
        return jsonify({'error': 'Document is not ready yet.'}), 400

    try:
        text    = extract_text(doc.file_path)
        summary = summarize_document(text)
        return jsonify({'summary': summary})
    except Exception as e:
        return jsonify({'error': str(e)}), 500