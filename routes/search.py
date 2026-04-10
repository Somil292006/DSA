from flask import Blueprint, render_template, request
from models.user import User

search_bp = Blueprint('search', __name__)

@search_bp.route('/search')
def search():
    query = request.args.get('q', '').strip()
    if query:
        # Search by username or skills
        search_filter = f"%{query}%"
        users = User.query.filter(
            (User.username.ilike(search_filter)) | 
            (User.skills.ilike(search_filter))
        ).all()
    else:
        users = []
    
    return render_template('search.html', users=users, query=query)
