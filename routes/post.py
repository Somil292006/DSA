from flask import Blueprint, render_template, request, redirect, url_for, flash, session
import os
from werkzeug.utils import secure_filename
from models.post import Post
from models.comment import Comment
from extensions import db
from utils.mentor_matching import match_mentors
from models.user import User

post_bp = Blueprint('post', __name__)

UPLOAD_FOLDER = os.path.join('static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

post_bp = Blueprint('post', __name__)

@post_bp.route('/')
@post_bp.route('/feed')
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('index.html', posts=posts)

@post_bp.route('/post/create', methods=['GET', 'POST'])
def create_post():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        tags = request.form['tags']
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                image_path = filename
        
        new_post = Post(
            title=title,
            description=description,
            tags=tags,
            image_path=image_path,
            user_id=session['user_id']
        )
        db.session.add(new_post)
        db.session.commit()
        
        return redirect(url_for('post.view_post', post_id=new_post.id))
        
    return render_template('create_post.html')

@post_bp.route('/post/<int:post_id>', methods=['GET'])
def view_post(post_id):
    post = Post.query.get_or_404(post_id)
    matched_mentors = match_mentors(post.tags)
    return render_template('post.html', post=post, matched_mentors=matched_mentors)

@post_bp.route('/post/<int:post_id>/comment', methods=['POST'])
def add_comment(post_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    content = request.form['content']
    new_comment = Comment(
        content=content,
        user_id=session['user_id'],
        post_id=post_id
    )
    db.session.add(new_comment)
    db.session.commit()
    return redirect(url_for('post.view_post', post_id=post_id))

@post_bp.route('/post/<int:post_id>/like', methods=['POST'])
def like_post(post_id):
    post = Post.query.get_or_404(post_id)
    post.likes += 1
    db.session.commit()
    return redirect(request.referrer or url_for('post.index'))
