from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LogoutView
from django.db import transaction
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import UserForm, ProfileForm
from .models import UserProfile


# Home Page
def home(request):
    return render(request, 'home.html')


# Registration Page
def register(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        userform = UserForm(request.POST)
        profileform = ProfileForm(request.POST, request.FILES)

        if userform.is_valid() and profileform.is_valid():

            with transaction.atomic():

                # Save User Details
                user = userform.save()

                # Save Profile Details
                profile = profileform.save(commit=False)

                profile.user = user

                profile.save()

            # Login after successful registration
            login(request, user)

            return redirect('home')

    else:

        userform = UserForm()
        profileform = ProfileForm()

    return render(
        request,
        'register.html',
        {
            'userform': userform,
            'profileform': profileform
        }
    )


# Login Page
def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            redirect_to = request.POST.get('next')
            if redirect_to and url_has_allowed_host_and_scheme(
                redirect_to,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(redirect_to)

            return redirect('profile')

    else:

        form = AuthenticationForm()

    return render(
        request,
        'login.html',
        {
            'form': form,
            'next': request.POST.get('next') or request.GET.get('next', ''),
        }
    )

@login_required
def profile(request):
    return render(
        request,
        'profile.html',
        {'profile': UserProfile.objects.filter(user=request.user).first()}
    )
