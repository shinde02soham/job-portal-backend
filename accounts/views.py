from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import check_password
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import ( RegisterRequestSerializer,UserProfileSerializer,JobSeekerProfileSerializer,LoginSerializer, CompanySerializers, JobSerilizers,ApplicationSerializers)

from .models import User, JobSeekerProfile, Company, Job, Application
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from .permissions import IsUser, IsEmployer, IsAdmin, IsAuthenticatedUser
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser




class RegisterView(APIView):
    def post(self, request):
        t = RegisterRequestSerializer(data=request.data)

        if t.is_valid():
            t.save()
            return Response({"message": "Registered"})

        return Response(t.errors)




class UserProfileView(APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request):
        user = request.user
        profile = JobSeekerProfile.objects.filter(user=user).first()

        return Response({
            "user": UserProfileSerializer(user).data,
            "profile": JobSeekerProfileSerializer(profile).data if profile else None
        })

    def put(self, request):
        user = request.user
        profile = JobSeekerProfile.objects.get(user=user)

        user_serializer = UserProfileSerializer(
            user,
            data=request.data,
            partial=True
        )

        if user_serializer.is_valid():
            user_serializer.save()
        else:
            return Response(user_serializer.errors, status=400)

        profile_serializer = JobSeekerProfileSerializer(
            profile,
            data=request.data,
            partial=True
        )

        if profile_serializer.is_valid():
            profile_serializer.save()
        else:
            return Response(profile_serializer.errors, status=400)

        return Response({
            "message": "Profile updated"
        })


class LoginView(APIView):
    def post(self, request):
        t = LoginSerializer(data=request.data)

        if t.is_valid():
            email = t.validated_data['email']
            password = t.validated_data['password']

            user = User.objects.filter(email=email).first()

            if user and check_password(password, user.password):
                refresh = RefreshToken()
                refresh['user_id'] = user.id

                return Response({
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                    "role": user.role
                })

            return Response({"message": "Invalid email or password"})

        return Response(t.errors)



class CompanyView(APIView):
    permission_classes = [IsEmployer]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = CompanySerializers(data=request.data)

        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data)

        return Response(serializer.errors)

    def get(self, request):
        company = Company.objects.filter(owner=request.user).first()

        if not company:
            return Response({"message": "Company not found"}, status=404)

        return Response(CompanySerializers(company).data)

    def put(self, request):

        print(request.data)
        print(request.FILES)
        company = Company.objects.filter(owner=request.user).first()

        if not company:
            return Response({"message": "Company not found"}, status=404)

        serializer = CompanySerializers(
            company,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors)

    def delete(self, request, id):
        company = Company.objects.get(id=id)

        if company.owner != request.user:
            return Response({"message": "Forbidden"}, status=403)

        company.isActive = False
        company.save()

        return Response({"message": "Company deactivated"})



class JobPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size' 




class JobView(APIView):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'GET':
            return []
        return [IsEmployer()]

    def post(self, request):
        serializer = JobSerilizers(data=request.data)

        if serializer.is_valid():

            company = Company.objects.filter(
                owner=request.user
            ).first()

            if not company:
                return Response(
                    {"message": "Company not found"},
                    status=404
                )

            serializer.save(company=company)

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=400
        )

    def get(self, request):

        keyword = request.GET.get('keyword')
        location = request.GET.get('location')
        jobType = request.GET.get('jobType')
        minSalary = request.GET.get('minSalary')
        maxSalary = request.GET.get('maxSalary')

        if request.user.is_authenticated and request.user.role == "EMPLOYER":
            jobs = Job.objects.filter(
                company__owner=request.user
            )
        else:
            jobs = Job.objects.all()

        if keyword:
            jobs = jobs.filter(
                Q(title__icontains=keyword) |
                Q(skills__icontains=keyword) |
                Q(company__name__icontains=keyword)
            )

        if location:
            jobs = jobs.filter(
                location__icontains=location
            )

        if jobType:
            jobs = jobs.filter(
                jobType=jobType
            )

        if minSalary:
            jobs = jobs.filter(
                salaryMin__gte=minSalary
            )

        if maxSalary:
            jobs = jobs.filter(
                salaryMax__lte=maxSalary
            )

        paginator = JobPagination()

        page = paginator.paginate_queryset(
            jobs,
            request
        )

        return paginator.get_paginated_response(
            JobSerilizers(
                page,
                many=True
            ).data
        )




class JobDetailView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return []
        return [IsEmployer()]

    def get(self, request, id):
        job = get_object_or_404(Job, id=id)
        return Response(JobSerilizers(job).data)

    

    def put(self, request, id):
        job = Job.objects.get(id=id)

        if job.company.owner != request.user:
         return Response({"message": "Forbidden"}, status=403)

        serializer = JobSerilizers(
        job,
        data=request.data,
        partial=True
    )

        if serializer.is_valid():
          serializer.save()
          return Response(serializer.data)

        return Response(serializer.errors, status=400)

       
    def delete(self, request, id):
        job = Job.objects.get(id=id)
        job.status = "INACTIVE"
        job.save()

        return Response({"message": "Job deactivated"})



class JobApplicationView(APIView):

    parser_classes = [JSONParser]

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsEmployer()]
        return [IsUser()]

    def get(self, request, jobId):

        job = get_object_or_404(Job, id=jobId)

        if job.company.owner != request.user:
            return Response(
                {"message": "Forbidden"},
                status=403
            )

        applications = Application.objects.filter(job=job)

        return Response(
            ApplicationSerializers(applications, many=True).data
        )

    def post(self, request, jobId):

        job = get_object_or_404(Job, id=jobId)

        if request.user.role != 'USER':
            return Response(
                {"message": "Only users can apply"},
                status=403
            )

        if job.status != 'OPEN':
            return Response(
                {"message": "Job is not active"},
                status=400
            )

        if Application.objects.filter(
            job=job,
            user=request.user
        ).exists():
            return Response(
                {"message": "Already applied"},
                status=400
            )

        cover_letter = request.data.get("coverLetter")

        if not cover_letter:
            return Response(
                {"message": "Cover letter is required"},
                status=400
            )

        application = Application.objects.create(
            job=job,
            user=request.user,
            coverLetter=cover_letter,
            status='PENDING'
        )

        return Response(
            ApplicationSerializers(application).data,
            status=201
        )






class MyApplicationsView(APIView):
    permission_classes = [IsUser]

    def get(self, request):
        applications = Application.objects.filter(user=request.user)
        return Response(ApplicationSerializers(applications, many=True).data)





class ApplicationStatusView(APIView):
    permission_classes = [IsEmployer]

    def patch(self, request, id):

        application = get_object_or_404(
            Application,
            id=id
        )

        if application.job.company.owner != request.user:
            return Response(
                {"message": "Forbidden"},
                status=403
            )

        new_status = request.data.get("status")


        if new_status == "SHORTLISTED":

            if application.status not in ["PENDING", "APPLIED"]:
                return Response(
                    {"message": "Invalid status transition"},
                    status=400
                )


        elif new_status == "SELECTED":

            if application.status != "SHORTLISTED":
                return Response(
                    {"message": "Invalid status transition"},
                    status=400
                )


        elif new_status == "REJECTED":

            if application.status not in [
                "PENDING",
                "APPLIED",
                "SHORTLISTED"
            ]:
                return Response(
                    {"message": "Invalid status transition"},
                    status=400
                )


        else:

            return Response(
                {"message": "Invalid status"},
                status=400
            )


        application.status = new_status
        application.save()


        return Response({
            "message": "Application status updated",
            "status": application.status
        })




class AdminUsersView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        users = User.objects.all()
        return Response(UserProfileSerializer(users, many=True).data) 





class AdminUserStatusView(APIView):
    permission_classes = [IsAdmin]

    def patch(self, request, id):
        user = User.objects.get(id=id)
        user.enabled = request.data.get("enabled")
        user.save()

        return Response({
            "message": "User status updated"
        })    




class AdminJobsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        jobs = Job.objects.all()
        return Response(JobSerilizers(jobs, many=True).data)

    def delete(self, request, id):
        job = Job.objects.get(id=id)
        job.delete()

        return Response({
            "message": "Job deleted"
        })


class AdminJobStatusView(APIView):
    permission_classes = [IsAdmin]

    def patch(self, request, id):
        job = Job.objects.get(id=id)
        job.status = request.data.get("status")
        job.save()

        return Response({
            "message": "Job status updated"
        }) 



class AdminApplicationsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        applications = Application.objects.all()
        return Response(ApplicationSerializers(applications, many=True).data)            

      