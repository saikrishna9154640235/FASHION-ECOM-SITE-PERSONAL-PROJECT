from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.conf import settings
from django.core.mail import send_mail
from .models import Profile
import uuid

def login_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user_obj = User.objects.filter(username=email).first()

        if not user_obj:
            messages.warning(request, 'Account not found.')
            return redirect(request.path_info)

        if not user_obj.profile.is_email_verified:
            messages.warning(request, 'Your account is not verified. Please check your email.')
            return redirect(request.path_info)

        user = authenticate(username=email, password=password)

        if user:
            login(request, user)
            return redirect('/')
        else:
            messages.warning(request, 'Invalid credentials')
            return redirect(request.path_info)

    return render(request, 'accounts/login.html')


from django.db import transaction

def register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name  = request.POST.get('last_name')
        email      = request.POST.get('email')
        password   = request.POST.get('password')

        if User.objects.filter(username=email).exists():
            messages.warning(request, 'Email is already taken.')
            return redirect(request.path_info)

        with transaction.atomic():
            # Create user
            user = User.objects.create(
                username=email,
                email=email,
                first_name=first_name,
                last_name=last_name
            )
            user.set_password(password)
            user.save()

            # Instead of creating another profile, update the existing one
            profile, created = Profile.objects.get_or_create(user=user)
            profile.email_token = str(uuid.uuid4())
            profile.is_email_verified = False
            profile.save()

        # Send activation email
        activation_link = f"http://127.0.0.1:8000/accounts/activate/{profile.email_token}/"
        subject = "Activate your account"
        message = f"Hi {first_name},\n\nPlease click the link below to verify your account:\n{activation_link}"
        send_mail(subject, message, settings.EMAIL_HOST_USER, [email])

        messages.success(request, 'Registration successful! Please check your email to verify your account.')
        return redirect('/accounts/login/')

    return render(request, 'accounts/register.html')



def activate_email(request, email_token):
    try:
        profile = Profile.objects.get(email_token=email_token)
        profile.is_email_verified = True
        profile.save()
        messages.success(request, "Your email has been verified. You can now log in.")
        return redirect('/accounts/login/')
    except Profile.DoesNotExist:
        return HttpResponse("Invalid or expired email token.")
