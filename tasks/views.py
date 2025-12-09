from django.shortcuts import render, redirect
from .models import Task
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .models import Task

@login_required
def task_list(request):
    tasks = Task.objects.filter(user=request.user)

    status = request.GET.get('status', 'all')  
    if status == 'completed':
        tasks = tasks.filter(is_completed=True)
    elif status == 'pending':
        tasks = tasks.filter(is_completed=False)

    q = request.GET.get('q', '')
    if q:
        tasks = tasks.filter(title__icontains=q)

    tasks = tasks.order_by('is_completed', 'due_date', '-created_at')

    if request.method == 'POST':
        title = request.POST.get('title')
        due_date = request.POST.get('due_date')  

        if title:
            Task.objects.create(
                user=request.user,
                title=title,
                due_date=due_date or None
            )
            return redirect('task_list')

    total = tasks.count()
    completed = tasks.filter(is_completed=True).count()
    percent = int(completed / total * 100) if total > 0 else 0

    context = {
        'tasks': tasks,
        'status': status,
        'q': q,
        'total': total,
        'completed': completed,
        'percent': percent,
    }
    return render(request, 'task_list.html', context)


def toggle_task(request, task_id):
    task = Task.objects.get(id=task_id)
    task.is_completed = not task.is_completed
    task.save()
    return redirect('task_list')


def delete_task(request, task_id):
    task = Task.objects.get(id=task_id)
    task.delete()
    return redirect('task_list')

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Password tidak sama.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username sudah dipakai.")
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            password=password1
        )
        login(request, user)
        return redirect('task_list')

    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('task_list')
        else:
            messages.error(request, "Username / password salah.")
            return redirect('login')

    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def toggle_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.is_completed = not task.is_completed
    task.save()
    return redirect('task_list')


@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    return redirect('task_list')


@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)

    if request.method == 'POST':
        title = request.POST.get('title')
        due_date = request.POST.get('due_date')

        if title:
            task.title = title
            task.due_date = due_date or None
            task.save()
            return redirect('task_list')

    return render(request, 'edit_task.html', {'task': task})
