from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import JobRequestForm, ReviewForm, SignUpForm, WorkerProfileForm
from .models import JobRequest, MemberProfile, Review, ServiceCategory, WorkerProfile


def home(request):
    categories = ServiceCategory.objects.annotate(worker_count=Count('workers'))
    workers = WorkerProfile.objects.filter(is_available=True).select_related('member__user').prefetch_related('categories', 'jobs__review')[:4]
    return render(request, 'marketplace/home.html', {'categories': categories, 'workers': workers})


def worker_list(request):
    workers = WorkerProfile.objects.filter(is_available=True).select_related('member__user').prefetch_related('categories', 'jobs__review')
    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    location = request.GET.get('location', '').strip()
    if query:
        workers = workers.filter(Q(member__user__first_name__icontains=query) | Q(member__user__username__icontains=query) | Q(bio__icontains=query) | Q(categories__name__icontains=query))
    if category_slug:
        workers = workers.filter(categories__slug=category_slug)
    if location:
        workers = workers.filter(member__location__icontains=location)
    return render(request, 'marketplace/workers.html', {
        'workers': workers.distinct(), 'categories': ServiceCategory.objects.all(),
        'query': query, 'selected_category': category_slug, 'location': location,
    })


def worker_detail(request, pk):
    worker = get_object_or_404(WorkerProfile.objects.select_related('member__user').prefetch_related('categories', 'jobs__review'), pk=pk)
    reviews = Review.objects.filter(job__worker=worker).select_related('author__user', 'job')
    request_form = JobRequestForm()
    request_form.fields['category'].queryset = worker.categories.all()
    return render(request, 'marketplace/worker_detail.html', {'worker': worker, 'reviews': reviews, 'request_form': request_form})


def sign_up(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        member = MemberProfile.objects.create(user=user, role=form.cleaned_data['role'], location=form.cleaned_data['location'], phone=form.cleaned_data['phone'])
        if member.role == MemberProfile.WORKER:
            worker = WorkerProfile.objects.create(
                member=member,
                bio=form.cleaned_data['bio'],
                years_experience=form.cleaned_data['years_experience'] if form.cleaned_data['years_experience'] is not None else 1,
                hourly_rate=form.cleaned_data['hourly_rate'] if form.cleaned_data['hourly_rate'] is not None else 5000,
            )
            worker.categories.set(form.cleaned_data['categories'])
        login(request, user)
        messages.success(request, 'Your UMURANGA account is ready.')
        return redirect('dashboard')
    return render(request, 'marketplace/signup.html', {'form': form})


@login_required
def dashboard(request):
    member = getattr(request.user, 'member_profile', None)
    if member is None:
        member = MemberProfile.objects.create(user=request.user)
    if member.role == MemberProfile.WORKER:
        worker = getattr(member, 'worker', None)
        jobs = JobRequest.objects.filter(worker=worker).select_related('client__user', 'category') if worker else JobRequest.objects.none()
        open_jobs = JobRequest.objects.filter(worker__isnull=True, category__workers=worker).select_related('client__user', 'category')[:5] if worker else JobRequest.objects.none()
    else:
        worker = None
        jobs = JobRequest.objects.filter(client=member).select_related('worker__member__user', 'category')
        open_jobs = JobRequest.objects.none()
    return render(request, 'marketplace/dashboard.html', {'member': member, 'worker': worker, 'jobs': jobs, 'open_jobs': open_jobs})


@login_required
def edit_worker_profile(request):
    member = getattr(request.user, 'member_profile', None)
    worker = getattr(member, 'worker', None) if member else None
    if worker is None:
        messages.error(request, 'Worker profile details are only available to worker accounts.')
        return redirect('dashboard')
    form = WorkerProfileForm(request.POST or None, instance=worker)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Your worker profile has been updated.')
        return redirect('dashboard')
    return render(request, 'marketplace/profile_form.html', {'form': form})


@login_required
def create_job(request):
    member = getattr(request.user, 'member_profile', None)
    if member is None:
        member = MemberProfile.objects.create(user=request.user)
    if member.role == MemberProfile.WORKER:
        messages.error(request, 'Worker accounts cannot post service requests.')
        return redirect('dashboard')
    form = JobRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        job = form.save(commit=False)
        job.client = member
        job.save()
        messages.success(request, 'Your request is posted. Available workers can now find it.')
        return redirect('dashboard')
    return render(request, 'marketplace/job_form.html', {'form': form})


@login_required
@require_POST
def request_worker(request, pk):
    member = getattr(request.user, 'member_profile', None)
    worker = get_object_or_404(WorkerProfile.objects.select_related('member'), pk=pk, is_available=True)
    if member is None or member.role != MemberProfile.CLIENT:
        messages.error(request, 'Sign in with a client account to contact a worker.')
        return redirect('worker_detail', pk=pk)
    form = JobRequestForm(request.POST)
    if form.is_valid() and worker.categories.filter(pk=form.cleaned_data['category'].pk).exists():
        job = form.save(commit=False)
        job.client = member
        job.worker = worker
        job.save()
        messages.success(request, 'Your request has been sent to the worker.')
        return redirect('dashboard')
    messages.error(request, 'Please complete the request details and try again.')
    return redirect('worker_detail', pk=pk)


@login_required
@require_POST
def update_job_status(request, pk):
    member = getattr(request.user, 'member_profile', None)
    job = get_object_or_404(JobRequest.objects.select_related('worker__member'), pk=pk)
    worker = getattr(member, 'worker', None) if member else None
    if worker is None:
        messages.error(request, 'Only the assigned worker can update this request.')
        return redirect('dashboard')
    next_status = request.POST.get('status')
    if job.worker_id is None:
        if next_status == JobRequest.ACCEPTED and job.status == JobRequest.REQUESTED and worker.categories.filter(pk=job.category_id).exists():
            job.worker = worker
            job.status = JobRequest.ACCEPTED
            job.save(update_fields=['worker', 'status', 'updated_at'])
            messages.success(request, 'You accepted this service request.')
        return redirect('dashboard')
    if job.worker.member_id != member.pk:
        messages.error(request, 'Only the assigned worker can update this request.')
        return redirect('dashboard')
    transitions = {JobRequest.REQUESTED: {JobRequest.ACCEPTED, JobRequest.DECLINED}, JobRequest.ACCEPTED: {JobRequest.IN_PROGRESS}, JobRequest.IN_PROGRESS: {JobRequest.COMPLETED}}
    if next_status in transitions.get(job.status, set()):
        job.status = next_status
        job.save(update_fields=['status', 'updated_at'])
        messages.success(request, f'Request updated to {job.get_status_display().lower()}.')
    return redirect('dashboard')


@login_required
@require_POST
def create_review(request, pk):
    member = getattr(request.user, 'member_profile', None)
    job = get_object_or_404(JobRequest.objects.select_related('client'), pk=pk, status=JobRequest.COMPLETED)
    if member is None or job.client_id != member.pk:
        messages.error(request, 'Only the client who posted this completed job can leave a review.')
        return redirect('dashboard')
    if hasattr(job, 'review'):
        messages.info(request, 'This job already has a review.')
        return redirect('dashboard')
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.job = job
        review.author = member
        review.save()
        messages.success(request, 'Thanks for sharing your experience.')
    return redirect('dashboard')
