from models.user import User

def match_mentors(tags_string):
    """
    Given a comma-separated string of tags, return a list of mentors
    that have overlapping skills.
    """
    if not tags_string:
        return []
    
    tags = [tag.strip().lower() for tag in tags_string.split(',')]
    
    # Get all mentors and faculty
    mentors = User.query.filter(User.role.in_(['mentor', 'faculty'])).all()
    
    matched_mentors = []
    for mentor in mentors:
        if mentor.skills:
            mentor_skills = [s.strip().lower() for s in mentor.skills.split(',')]
            # Check overlap
            if set(tags).intersection(set(mentor_skills)):
                matched_mentors.append(mentor)
                
    return matched_mentors
