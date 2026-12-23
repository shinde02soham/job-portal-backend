from ..models import User, Company, Job, Application

def get_user_by_email(email):
    return User.objects.get(email=email)

def get_users_by_role(role):
    return User.objects.filter(role=role)

def get_companies_by_owner(user_id):
    return Company.objects.filter(owner__id=user_id)

def get_user_applications(user_id):
    return Application.objects.filter(user__id=user_id)

def get_active_jobs():
    return Job.objects.filter(status="active")