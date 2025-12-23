from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category, Customer, Order, OrderItem, Review
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm, CustomerUpdateForm, ReviewForm
import datetime
from django.db.models import Q

# --- NEW IMPORTS FOR EMAIL ---
from django.core.mail import send_mail
from django.conf import settings

# --- HOME & SEARCH ---
def home(request):
    query = request.GET.get('search')
    products = Product.objects.all()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    
    categories = Category.objects.all()
    context = {'products': products, 'categories': categories}
    return render(request, 'store/index.html', context)

def category_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    categories = Category.objects.all()
    context = {'products': products, 'categories': categories, 'current_category': category}
    return render(request, 'store/index.html', context)

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = Review.objects.filter(product=product).order_by('-created_at')
    return render(request, 'store/product_detail.html', {'product': product, 'reviews': reviews})

# --- REVIEWS ---
@login_required
def submit_review(request, product_id):
    if request.method == 'POST':
        try:
            reviews = Review.objects.get(user=request.user, product__id=product_id)
            form = ReviewForm(request.POST, instance=reviews)
            form.save()
            return redirect('product_detail', product_id=product_id)
        except Review.DoesNotExist:
            form = ReviewForm(request.POST)
            if form.is_valid():
                data = Review()
                data.subject = form.cleaned_data['subject']
                data.rating = form.cleaned_data['rating']
                data.review = form.cleaned_data['review']
                data.ip = request.META.get('REMOTE_ADDR')
                data.product_id = product_id
                data.user_id = request.user.id
                data.save()
                return redirect('product_detail', product_id=product_id)
    return redirect('product_detail', product_id=product_id)

# --- AUTH ---
def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.username = form.cleaned_data['email']
            user.save()
            Customer.objects.create(user=user, phone=form.cleaned_data['phone'], gender=form.cleaned_data['gender'], dob=form.cleaned_data['dob'])
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'store/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'store/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

# --- PROFILE ---
@login_required
def profile_view(request):
    customer, created = Customer.objects.get_or_create(user=request.user)
    return render(request, 'store/profile.html', {'customer': customer})

@login_required
def edit_profile(request):
    customer = request.user.customer
    user = request.user
    if request.method == 'POST':
        form = CustomerUpdateForm(request.POST, instance=customer)
        if form.is_valid():
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()
            form.save()
            return redirect('profile')
    else:
        initial_data = {'first_name': user.first_name, 'last_name': user.last_name, 'email': user.email, 'phone': customer.phone, 'gender': customer.gender, 'dob': customer.dob}
        form = CustomerUpdateForm(instance=customer, initial=initial_data)
    return render(request, 'store/edit_profile.html', {'form': form})

# --- CART & ORDERS ---
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    customer, created = Customer.objects.get_or_create(user=request.user)
    order, created = Order.objects.get_or_create(customer=customer, complete=False)
    orderItem, created = OrderItem.objects.get_or_create(order=order, product=product)
    orderItem.quantity += 1
    orderItem.save()
    return redirect('cart')

@login_required
def update_cart(request, item_id, action):
    item = get_object_or_404(OrderItem, id=item_id)
    if action == 'increase': item.quantity += 1
    elif action == 'decrease': item.quantity -= 1
    item.save()
    if item.quantity <= 0: item.delete()
    return redirect('cart')

@login_required
def cart(request):
    customer, created = Customer.objects.get_or_create(user=request.user)
    order, created = Order.objects.get_or_create(customer=customer, complete=False)
    items = order.orderitem_set.all()
    context = {'items': items, 'order': order}
    return render(request, 'store/cart.html', context)

# --- NEW CHECKOUT WITH EMAIL ---
@login_required
def checkout(request):
    customer = request.user.customer
    order, created = Order.objects.get_or_create(customer=customer, complete=False)
    
    # 1. Order Complete
    order.transaction_id = datetime.datetime.now().timestamp()
    order.complete = True
    order.save()

    # 2. Email Logic
    subject = f"Order Confirmed - ShopFlow Order #{order.id}"
    message = f"Hi {request.user.first_name},\n\nThank you for shopping with ShopFlow!\n\nHere is your Bill Summary:\n"
    
    items = order.orderitem_set.all()
    for item in items:
        message += f"{item.product.name} (Qty: {item.quantity}) - Rs. {item.get_total}\n"
    
    message += f"\nGrand Total: Rs. {order.get_cart_total}\n\nYour order will be delivered soon.\n\nTeam ShopFlow"
    
    email_from = settings.EMAIL_HOST_USER
    recipient_list = [request.user.email, ]
    
    try:
        send_mail(subject, message, email_from, recipient_list)
        print("--- EMAIL SENT SUCCESSFULLY IN CMD ---")
    except:
        print("--- EMAIL FAILED ---")

    return render(request, 'store/checkout_success.html', {'order': order})

@login_required
def orders_view(request):
    customer = request.user.customer
    orders = Order.objects.filter(customer=customer, complete=True).order_by('-date_ordered')
    return render(request, 'store/orders.html', {'orders': orders})