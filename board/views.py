from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail

from .models import Post, Response, OneTimeCode
from .forms import RegisterForm, ConfirmCodeForm, PostForm, ResponseForm
from .filters import ResponseFilter

def register_view(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password'])
        user.is_active = False  # Активируется только после ввода кода!
        user.save()

        code = OneTimeCode.generate_code()
        OneTimeCode.objects.create(user=user, code=code)

        send_mail(
            subject='Код подтверждения регистрации на MMORPG Доске объявлений',
            message=f'Ваш код подтверждения: {code}',
            from_email=None,
            recipient_list=[user.email],
        )
        request.session['pending_user_id'] = user.id
        return redirect('confirm_code')
    return render(request, 'registration/register.html', {'form': form})

def confirm_code_view(request):
    user_id = request.session.get('pending_user_id')
    if not user_id:
        return redirect('register')
    user = get_object_or_404(User, pk=user_id)
    form = ConfirmCodeForm(request.POST or None)

    if form.is_valid():
        entered_code = form.cleaned_data['code'].strip()
        otp = OneTimeCode.objects.filter(user=user, code=entered_code).first()
        if otp:
            user.is_active = True
            user.save()
            otp.delete()
            del request.session['pending_user_id']
            login(request, user)
            return redirect('post_list')
        else:
            form.add_error('code', 'Неверный код подтверждения.')

    return render(request, 'registration/confirm_code.html', {'form': form, 'email': user.email})

def post_list(request):
    posts = Post.objects.all()
    return render(request, 'board/post_list.html', {'posts': posts})

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = ResponseForm(request.POST or None)
    if request.method == 'POST' and request.user.is_authenticated:
        if form.is_valid():
            resp = form.save(commit=False)
            resp.post = post
            resp.author = request.user
            resp.save()
            return redirect('post_detail', pk=post.pk)
    return render(request, 'board/post_detail.html', {'post': post, 'form': form})

@login_required
def post_create(request):
    form = PostForm(request.POST or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('post_detail', pk=post.pk)
    return render(request, 'board/post_form.html', {'form': form, 'title': 'Создать объявление'})

@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        raise PermissionDenied
    form = PostForm(request.POST or None, instance=post)
    if form.is_valid():
        form.save()
        return redirect('post_detail', pk=post.pk)
    return render(request, 'board/post_form.html', {'form': form, 'title': 'Редактировать объявление'})

@login_required
def my_responses(request):
    """Приватная страница автора со всеми откликами на его объявления."""
    qs = Response.objects.filter(post__author=request.user)
    resp_filter = ResponseFilter(request.GET, queryset=qs, user=request.user)
    return render(request, 'board/my_responses.html', {'filter': resp_filter})

@login_required
def response_accept(request, pk):
    resp = get_object_or_404(Response, pk=pk, post__author=request.user)
    resp.is_accepted = True
    resp.save()
    return redirect('my_responses')

@login_required
def response_delete(request, pk):
    resp = get_object_or_404(Response, pk=pk, post__author=request.user)
    resp.delete()
    return redirect('my_responses')
