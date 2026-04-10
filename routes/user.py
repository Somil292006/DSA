from flask import Blueprint, render_template, session, redirect, url_for, request
import os
from werkzeug.utils import secure_filename
from models.user import User
from extensions import db

UPLOAD_FOLDER = os.path.join('static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

user_bp = Blueprint('user', __name__)

@user_bp.route('/profile/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    return render_template('profile.html', user=user)

@user_bp.route('/profile/edit', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user = User.query.get_or_404(session['user_id'])
    
    if request.method == 'POST':
        user.bio = request.form.get('bio', '')
        user.skills = request.form.get('skills', '')
        
        if 'profile_pic' in request.files:
            file = request.files['profile_pic']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                user.profile_picture = filename
                
        db.session.commit()
        return redirect(url_for('user.profile', username=user.username))
        
    return render_template('edit_profile.html', user=user)
