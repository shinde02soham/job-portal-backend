from django.db import models


class User(models.Model):

    ROLE_CHOICES = [
        ('USER', 'USER'),
        ('EMPLOYER', 'EMPLOYER'),
        ('ADMIN', 'ADMIN'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='USER'
    )

    enabled = models.BooleanField(default=True)
    createdAt = models.DateTimeField(auto_now_add=True)

    @property
    def is_authenticated(self):
        return True

    def __str__(self):
        return self.email


class JobSeekerProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    headline = models.CharField(max_length=200, blank=True)
    skills = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    resumePath = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.user.email


class Company(models.Model):

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='companies'
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=150)

    logo = models.ImageField(
        upload_to='company_logos/',
        blank=True,
        null=True
    )

    isActive = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    

class Job(models.Model):

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='jobs',
        null=True,
        blank=True
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    skills = models.TextField()
    salaryMin = models.DecimalField(max_digits=10, decimal_places=2)
    salaryMax = models.DecimalField(max_digits=10, decimal_places=2)
    location = models.CharField(max_length=150)
    jobType = models.CharField(max_length=50)
    status = models.CharField(max_length=50)
    postedAt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Application(models.Model):

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    coverLetter = models.TextField()
    status = models.CharField(max_length=50)
    appliedAt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.job.title}"