from rest_framework import serializers
from .models import User, JobSeekerProfile, Company, Job, Application
from django.contrib.auth.hashers import make_password


class RegisterRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['name', 'email', 'password', 'phone', 'role']

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email Already Exist.")
        return value

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        validated_data['role'] = 'USER'
        return User.objects.create(**validated_data)


class CompanySerializers(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = '__all__'


class JobSerilizers(serializers.ModelSerializer):

    companyName = serializers.CharField(source='company.name', read_only=True)
    companyLogo = serializers.ImageField(source='company.logo', read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title','description', 'skills','salaryMin','salaryMax','location','jobType','status','company','companyName',
            'companyLogo'
        ]
        extra_kwargs = {
            'company': {'required': False}
        }

    def validate(self, data):
        if data.get('salaryMin') is not None and data.get('salaryMax') is not None:
            if data['salaryMin'] > data['salaryMax']:
                raise serializers.ValidationError(
                    "salary cannot greater than salarymax."
                )
        return data

    def validate_jobType(self, value):
        if value not in ['FULL_TIME', 'PART_TIME', 'INTERNSHIP']:
            raise serializers.ValidationError("Invalid job type.")
        return value

    

class ApplicationSerializers(serializers.ModelSerializer):

    job_title = serializers.CharField(
        source='job.title',
        read_only=True
    )

    company = serializers.CharField(
        source='job.company.name',
        read_only=True
    )

    applicant_name = serializers.CharField(
        source='user.name',
        read_only=True
    )

    applicant_email = serializers.CharField(
        source='user.email',
        read_only=True
    )

    class Meta:
        model = Application

        fields = [
            'id',
            'job',
            'job_title',
            'company',
            'user',
            'applicant_name',
            'applicant_email',
            'coverLetter',
            'status',
            'appliedAt'
        ]


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['name', 'phone', 'role','enabled']


class JobSeekerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobSeekerProfile
        fields = ['headline', 'skills', 'experience', 'resumePath']


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()