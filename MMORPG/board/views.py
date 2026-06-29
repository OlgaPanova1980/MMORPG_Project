import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.core.mail import send_mail
from django.views.generic import ListView, CreateView, DetailView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from .models import Ad, OneTimeCode, Response


class AdListView(ListView):
    model = Ad
    template_name = 'board/index.html'
    context_object_name = 'ads'
    ordering = ['-created_at']


class AdDetailView(DetailView):
    model = Ad
    template_name = 'board/ad_detail.html'
    context_object_name = 'ad'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['responses'] = Response.objects.filter(ad=self.object)
        return context


class AdCreateView(LoginRequiredMixin, CreateView):
    model = Ad
    template_name = 'board/ad_form.html'
    fields = ['category', 'title', 'text']
    success_url = reverse_lazy('index')

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class ResponseCreateView(LoginRequiredMixin, CreateView):
    model = Response
    fields = ['text']
    template_name = 'board/response_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.ad = get_object_or_404(Ad, id=self.kwargs['ad_id'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('ad_detail', kwargs={'pk': self.kwargs['ad_id']})


class DashboardListView(LoginRequiredMixin, ListView):
    model = Response
    template_name = 'board/dashboard.html'
    context_object_name = 'responses'

    def get_queryset(self):
        return Response.objects.filter(ad__author=self.request.user).order_by('-created_at')


def accept_response(request, pk):
    response = get_object_or_404(Response, id=pk, ad__author=request.user)
    response.status = True
    response.save()
    if response.author.email:
        send_mail(
            subject='Ваш отклик принят!',
            message=f'Автор объявления "{response.ad.title}" принял ваш отклик.',
            from_email='mmorpg_board@site.com',
            recipient_list=[response.author.email],
        )
    return redirect('dashboard')


def delete_response(request, pk):
    response = get_object_or_404(Response, id=pk, ad__author=request.user)
    response.delete()
    return redirect('dashboard')


class RegisterView(CreateView):
    model = User
    form_class = UserCreationForm
    template_name = 'board/register.html'

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False
        user.save()

        code_str = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        OneTimeCode.objects.create(user=user, code=code_str)

        send_mail(
            subject='Код подтверждения регистрации',
            message=f'Ваш одноразовый код подтверждения: {code_str}',
            from_email='mmorpg_board@site.com',
            recipient_list=[user.email if user.email else 'test@test.com'],
        )

        return redirect('verify_code', user_id=user.id)


def verify_code_view(request, user_id):
    if request.method == 'POST':
        input_code = request.POST.get('code')
        try:
            code_obj = OneTimeCode.objects.get(user_id=user_id, code=input_code)
            user = code_obj.user
            user.is_active = True
            user.save()
            code_obj.delete()
            login(request, user)
            return redirect('index')
        except OneTimeCode.DoesNotExist:
            return render(request, 'board/verify.html', {'error': 'Неверный код!', 'user_id': user_id})

    return render(request, 'board/verify.html', {'user_id': user_id})


