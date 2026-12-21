from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LogoutView
from django.db import transaction

from .forms import UserForm, ProfileForm


# Home Page
def home(request):
    return render(request, 'home.html')


# Registration Page
def register(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        userform = UserForm(request.POST)
        profileform = ProfileForm(request.POST)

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

            return redirect('home')

    else:

        form = AuthenticationForm()

    return render(
        request,
        'login.html',
        {'form': form}
    )