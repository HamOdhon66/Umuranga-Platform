from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class ServiceCategory(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    description = models.CharField(max_length=180, blank=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'service categories'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class MemberProfile(models.Model):
    CLIENT = 'client'
    WORKER = 'worker'
    ROLE_CHOICES = [(CLIENT, 'Client'), (WORKER, 'Worker')]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='member_profile')
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default=CLIENT)
    location = models.CharField(max_length=100, default='Kigali')
    phone = models.CharField(max_length=24, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.get_role_display()})'


class WorkerProfile(models.Model):
    member = models.OneToOneField(MemberProfile, on_delete=models.CASCADE, related_name='worker')
    bio = models.TextField(max_length=700, blank=True)
    years_experience = models.PositiveSmallIntegerField(default=1)
    hourly_rate = models.PositiveIntegerField(default=5000, help_text='Rwandan francs per hour')
    is_available = models.BooleanField(default=True)
    categories = models.ManyToManyField(ServiceCategory, related_name='workers')

    class Meta:
        ordering = ['member__user__first_name', 'member__user__username']

    def __str__(self):
        return f'Worker: {self.member}'

    @property
    def average_rating(self):
        result = self.jobs.filter(review__isnull=False).aggregate(value=models.Avg('review__rating'))
        return result['value']


class JobRequest(models.Model):
    REQUESTED = 'requested'
    ACCEPTED = 'accepted'
    IN_PROGRESS = 'in_progress'
    COMPLETED = 'completed'
    DECLINED = 'declined'
    STATUS_CHOICES = [
        (REQUESTED, 'Awaiting response'),
        (ACCEPTED, 'Accepted'),
        (IN_PROGRESS, 'In progress'),
        (COMPLETED, 'Completed'),
        (DECLINED, 'Declined'),
    ]

    client = models.ForeignKey(MemberProfile, on_delete=models.CASCADE, related_name='jobs_posted')
    worker = models.ForeignKey(WorkerProfile, on_delete=models.SET_NULL, related_name='jobs', null=True, blank=True)
    category = models.ForeignKey(ServiceCategory, on_delete=models.PROTECT, related_name='job_requests')
    title = models.CharField(max_length=120)
    description = models.TextField(max_length=1200)
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=REQUESTED)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Review(models.Model):
    job = models.OneToOneField(JobRequest, on_delete=models.CASCADE, related_name='review')
    author = models.ForeignKey(MemberProfile, on_delete=models.CASCADE, related_name='reviews_written')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.rating}/5 for {self.job}'
