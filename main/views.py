from django.db.models import ExpressionWrapper, F, FloatField
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import authenticate, login, logout
from django.views import View

from .models import *


class HomeView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        return render(request, 'sections.html')


class ProductsView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        products = Product.objects.filter(branch=request.user.branch).annotate(
            total_value=ExpressionWrapper(
                F('quantity') * F('price'),
                output_field=FloatField()
            )
        ).order_by('-total_value')

        context = {
            'products': products,
        }
        return render(request, 'products.html', context)

    def post(self, request):
        Product.objects.create(
            name=request.POST.get('name'),
            brand=request.POST.get('brand', "Local"),
            price=request.POST.get('price'),
            quantity=request.POST.get('quantity', 0),
            unit=request.POST.get('unit', 'dona'),
            branch=request.user.branch,
        )
        return redirect('products')


class ClientsView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        clients = Client.objects.filter(branch=request.user.branch).order_by('-debt')
        context = {
            'clients': clients,
        }
        return render(request, 'clients.html', context)

    def post(self, request):
        Client.objects.create(
            name=request.POST.get('name'),
            shop_name=request.POST.get('shop_name'),
            phone_number=request.POST.get('phone_number'),
            address=request.POST.get('address'),
            debt=request.POST.get('debt') if request.POST.get('debt') else 0,
            branch=request.user.branch
        )
        return redirect('clients')


class ClientDeleteConfirmView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request, pk):
        client = get_object_or_404(Client, pk=pk, branch=request.user.branch)
        context = {
            'client': client,
        }
        return render(request, 'client-delete-confirm.html', context)


class ClientDeleteView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request, pk):
        client = get_object_or_404(Client, pk=pk, branch=request.user.branch)
        client.delete()
        return redirect('clients')


class ClientUpdateView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request, pk):
        client = get_object_or_404(Client, pk=pk, branch=request.user.branch)
        context = {
            'client': client,
        }
        return render(request, 'client-update.html', context)

    def post(self, request, pk):
        Client.objects.filter(pk=pk).update(
            name=request.POST.get('name'),
            shop_name=request.POST.get('shop_name'),
            phone_number=request.POST.get('phone_number'),
            address=request.POST.get('address'),
            debt=request.POST.get('debt') if request.POST.get('debt') else 0,
            branch=request.user.branch
        )
        return redirect('clients')


class LoginView(View):
    def get(self, request):
        return render(request, 'login.html')

    def post(self, request):
        user = authenticate(
            username=request.POST.get('username'),
            password=request.POST.get('password')
        )
        if user:
            login(request, user)
            return redirect('home')
        return self.get(request)


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('login')
