from django.contrib import admin
from .models import Category, Product, Customer, Order, OrderItem, Review

# 1. Order ke andar Items dikhane ke liye (Inline)
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0  # Extra khali dabba nahi dikhayega
    readonly_fields = ['product', 'quantity', 'get_total'] # Edit nahi kar sakte

# 2. Order Table ko sundar banane ke liye
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'date_ordered', 'complete', 'get_cart_items', 'get_cart_total') # Columns
    list_filter = ('complete', 'date_ordered') # Side mein filter
    search_fields = ('transaction_id', 'customer__user__username') # Search bar
    inlines = [OrderItemInline] # Items ko order ke andar jod diya

# 3. Product Table customization
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category', 'quantity')
    list_filter = ('category',)
    search_fields = ('name',)

# 4. Review customization
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('subject', 'rating', 'product', 'user')
    readonly_fields = ('user', 'product', 'rating', 'review') # Admin review edit na kare, bas delete kare

# Models Register karna
admin.site.register(Customer)
admin.site.register(Category)
admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Review, ReviewAdmin)
# OrderItem ko alag se register karne ki zaroorat nahi kyunki wo Order ke andar dikhega