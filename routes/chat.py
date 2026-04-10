from flask import Blueprint, render_template, request, session, redirect, url_for
from models.message import Message
from models.user import User
from extensions import db
from sqlalchemy import or_, and_

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/chat')
def inbox():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    current_user_id = session['user_id']
    
    # Query all messages involving this user
    messages = Message.query.filter(
        or_(Message.sender_id == current_user_id, Message.recipient_id == current_user_id)
    ).order_by(Message.timestamp.desc()).all()
    
    # Extract unique users and their most recent message
    conversations = {}
    for msg in messages:
        other_user_id = msg.recipient_id if msg.sender_id == current_user_id else msg.sender_id
        if other_user_id not in conversations:
            other_user = User.query.get(other_user_id)
            conversations[other_user_id] = {
                'user': other_user,
                'last_message': msg
            }
            
    # Convert back to list and sort by timestamp
    conv_list = list(conversations.values())
    conv_list.sort(key=lambda x: x['last_message'].timestamp, reverse=True)
    
    return render_template('inbox.html', conversations=conv_list)

@chat_bp.route('/chat/<int:user_id>', methods=['GET', 'POST'])
def chat_view(user_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    current_user_id = session['user_id']
    other_user = User.query.get_or_404(user_id)
    
    if current_user_id == user_id:
        return redirect(url_for('chat.inbox'))
        
    if request.method == 'POST':
        content = request.form.get('content')
        if content and content.strip():
            msg = Message(
                sender_id=current_user_id,
                recipient_id=user_id,
                content=content.strip()
            )
            db.session.add(msg)
            db.session.commit()
            return redirect(url_for('chat.chat_view', user_id=user_id))
            
    messages = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user_id, Message.recipient_id == user_id),
            and_(Message.sender_id == user_id, Message.recipient_id == current_user_id)
        )
    ).order_by(Message.timestamp.asc()).all()
    
    return render_template('chat.html', other_user=other_user, messages=messages)
