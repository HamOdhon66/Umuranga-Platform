from django.contrib import admin

from .models import JobRequest, MemberProfile, Review, ServiceCategory, WorkerProfile


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'location', 'created_at')
    list_filter = ('role', 'location')
    search_fields = ('user__username', 'user__first_name', 'phone')


@admin.register(WorkerProfile)
class WorkerProfileAdmin(admin.ModelAdmin):
    list_display = ('member', 'years_experience', 'hourly_rate', 'is_available')
    list_filter = ('is_available', 'categories')
    filter_horizontal = ('categories',)


@admin.register(JobRequest)
class JobRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'client', 'worker', 'category', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'description', 'client__user__username')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('job', 'author', 'rating', 'created_at')
    list_filter = ('rating',)
