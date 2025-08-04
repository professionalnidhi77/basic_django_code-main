from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ContactMessage, UploadedFile
from .forms import UploadFileForm, ContactForm
import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import ensure_csrf_cookie
from .chatbot import get_bot_response
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI(api_key='your-api-key')

# Home page
def home(request):
    return render(request, 'accounts/home.html')

# About page
def about(request):
    return render(request, 'accounts/about.html')

# Contact Form
def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Your message has been sent successfully!")
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'accounts/contact.html', {'form': form})

# User Dashboard (requires login)
@login_required
def dashboard(request):
    files = UploadedFile.objects.all()  # Or filter by user if needed
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "File uploaded successfully!")
            return redirect('dashboard')
    else:
        form = UploadFileForm()
    return render(request, 'accounts/dashboard.html', {'form': form, 'files': files})

# User Login
def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    error = None
    print("Starting login process...")
    
    if request.method == "POST":
        print("Received POST request")
        username = request.POST.get('username')
        password = request.POST.get('password')
        print(f"Login attempt - Username: {username}")
        
        try:
            user = authenticate(request, username=username, password=password)
            print(f"Authentication result - User: {user}")
            
            if user is not None:
                print("User authenticated successfully")
                login(request, user)
                print(f"User {username} logged in successfully")
                messages.success(request, f"Welcome back, {username}!")
                return redirect('dashboard')
            else:
                print("Authentication failed - Invalid credentials")
                error = "Invalid username or password."
                messages.error(request, error)
        except Exception as e:
            print(f"Login error occurred: {str(e)}")
            error = "An error occurred during login. Please try again."
            messages.error(request, error)
    
    return render(request, 'accounts/login.html', {'error': error})
# User Logout
@login_required
def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('login')

# File Upload (requires login)
@login_required
def upload_file(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "File uploaded successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Error uploading file. Please try again.")
    return redirect('dashboard')

# Chat page (requires login)
@login_required
@ensure_csrf_cookie
def chat(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            message = data.get('message', '').strip()
            
            if not message:
                return JsonResponse({'error': 'Please enter a message'}, status=400)
            
            # Get response from the chatbot
            try:
                bot_response = get_bot_response(message)
                return JsonResponse({'response': bot_response})
            except Exception as e:
                print(f"Chatbot error: {str(e)}")
                return JsonResponse({
                    'error': 'An error occurred while processing your request. Please try again.'
                }, status=500)
                
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid request format'}, status=400)
        except Exception as e:
            print(f"Chat view error: {str(e)}")
            return JsonResponse({'error': 'An unexpected error occurred'}, status=500)
    
    # For GET request, just render the chat template
    return render(request, 'accounts/chat.html')

def user_signup(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
        else:
            user = User.objects.create_user(username=username, password=password1)
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('login')
    return render(request, 'accounts/signup.html')
