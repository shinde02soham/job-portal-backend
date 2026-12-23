from django.urls import path, include
from .views import RegisterView, UserProfileView, LoginView, CompanyView, JobView, JobDetailView, JobApplicationView, MyApplicationsView, ApplicationStatusView, AdminUsersView, AdminUserStatusView, AdminJobsView, AdminJobStatusView, AdminApplicationsView

urlpatterns = [
    path('api/', RegisterView.as_view()),
    path('api/users/me/', UserProfileView.as_view()),
    path('api/login/', LoginView.as_view()),
    path('companies/', CompanyView.as_view()),
    path('jobs/', JobView.as_view()),
    path('jobs/<int:id>/', JobDetailView.as_view()),
    path('jobs/<int:jobId>/applications/', JobApplicationView.as_view()),
    path('applications/my/', MyApplicationsView.as_view()),
    path('applications/<int:id>/status/', ApplicationStatusView.as_view()),
    path('api-auth/', include('rest_framework.urls')),
    path('api/admin/users/', AdminUsersView.as_view()),
    path('api/admin/users/<int:id>/status/', AdminUserStatusView.as_view()),
    path('api/admin/jobs/', AdminJobsView.as_view()),
    path('api/admin/jobs/<int:id>/', AdminJobsView.as_view()),
    path('api/admin/jobs/<int:id>/status/', AdminJobStatusView.as_view()),
    path('api/admin/applications/', AdminApplicationsView.as_view()),
]