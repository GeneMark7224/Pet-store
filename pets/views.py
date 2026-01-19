from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db.models import Q
from .models import *
from .forms import *

# Home page
def home(request):
    featured_pets = Pet.objects.filter(is_featured=True, status='available')[:6]
    categories = Category.objects.all()
    guides = CareGuide.objects.filter(is_published=True)[:3]
    
    context = {
        'featured_pets': featured_pets,
        'categories': categories,
        'guides': guides,
    }
    return render(request, 'home.html', context)

# Authentication views
def register(request):
    if request.method == 'POST':
        user_form = UserCreationForm(request.POST)
        profile_form = UserProfileForm(request.POST)
        
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
    else:
        user_form = UserCreationForm()
        profile_form = UserProfileForm()
    
    return render(request, 'accounts/register.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('home')

# Pet listings
def pet_list(request):
    pets = Pet.objects.filter(status='available')
    category_id = request.GET.get('category')
    
    if category_id:
        pets = pets.filter(category_id=category_id)
    
    search_query = request.GET.get('q')
    if search_query:
        pets = pets.filter(
            Q(name__icontains=search_query) |
            Q(species__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    categories = Category.objects.all()
    
    context = {
        'pets': pets,
        'categories': categories,
    }
    return render(request, 'pets/list.html', context)

def pet_detail(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    context = {
        'pet': pet,
    }
    return render(request, 'pets/detail.html', context)

@login_required
def add_pet(request):
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            pet.seller = request.user.userprofile
            pet.save()
            messages.success(request, 'Pet listing added successfully!')
            return redirect('pet_detail', pet_id=pet.id)
    else:
        form = PetForm()
    
    return render(request, 'pets/add.html', {'form': form})

# Seller directory
def seller_directory(request):
    sellers = UserProfile.objects.filter(role='seller', is_verified=True)
    context = {
        'sellers': sellers,
    }
    return render(request, 'sellers/directory.html', context)

def seller_detail(request, seller_id):
    seller = get_object_or_404(UserProfile, id=seller_id, role='seller')
    pets = Pet.objects.filter(seller=seller, status='available')
    reviews = Review.objects.filter(seller=seller, is_approved=True)
    
    context = {
        'seller': seller,
        'pets': pets,
        'reviews': reviews,
    }
    return render(request, 'sellers/detail.html', context)

# Care guides
def care_guides(request):
    guides = CareGuide.objects.filter(is_published=True)
    
    category_id = request.GET.get('category')
    if category_id:
        guides = guides.filter(category_id=category_id)
    
    categories = Category.objects.all()
    
    context = {
        'guides': guides,
        'categories': categories,
    }
    return render(request, 'guides/list.html', context)

def guide_detail(request, guide_id):
    guide = get_object_or_404(CareGuide, id=guide_id, is_published=True)
    guide.views += 1
    guide.save()
    
    context = {
        'guide': guide,
    }
    return render(request, 'guides/detail.html', context)

# Cart and orders
@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.pet.price * item.quantity for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'cart/view.html', context)

@login_required
def add_to_cart(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id, status='available')
    
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        pet=pet,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    messages.success(request, f'{pet.name} added to cart!')
    return redirect('cart')

@login_required
def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')

@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart')
    
    if request.method == 'POST':
        # Create order
        import random
        order_number = f"ORD-{random.randint(10000, 99999)}"
        
        order = Order.objects.create(
            order_number=order_number,
            user=request.user,
            total_price=sum(item.pet.price * item.quantity for item in cart_items),
            shipping_address=request.POST.get('shipping_address', ''),
            notes=request.POST.get('notes', '')
        )
        
        # Create order items
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                pet=cart_item.pet,
                quantity=cart_item.quantity,
                price_at_purchase=cart_item.pet.price
            )
            
            # Update pet status
            pet = cart_item.pet
            pet.status = 'sold'
            pet.save()
        
        # Clear cart
        cart_items.delete()
        
        messages.success(request, f'Order #{order_number} placed successfully!')
        return redirect('order_detail', order_id=order.id)
    
    total = sum(item.pet.price * item.quantity for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'cart/checkout.html', context)

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'orders': orders,
    }
    return render(request, 'orders/history.html', context)

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    context = {
        'order': order,
    }
    return render(request, 'orders/detail.html', context)

# About and contact pages
def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')

def faq(request):
    return render(request, 'faq.html')

def terms(request):
    return render(request, 'terms.html')