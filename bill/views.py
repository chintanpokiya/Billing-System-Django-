from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login ,logout
from django.contrib.auth import logout
from django.contrib import messages
from .models import Category, FoodItem
from .forms import FoodItemForm,CategoryForm
import datetime
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
import json

def loginUser(request):
    if request.method=="POST":
        username=request.POST.get('username')
        password=request.POST.get('password')
        user = authenticate(username=username,password=password)
        if user is not None:
            login(request,user)
            return redirect("/")
        else:
            return render(request,"login.html")
    return render(request, "login.html")

def registerUser(request):
   if request.method=="POST":
      username=request.POST.get('username')
      email=request.POST.get('email')
      password=request.POST.get('password')
      confirm_password=request.POST.get('confirm_password')

      if password!=confirm_password:
         messages.error(request,"passwords Do not Match")
         return render(request,"register.html")

      if User.objects.filter(username=username).exists():
         messages.error(request,"Username Already Taken")
         return render(request,"register.html")
      
      user=User.objects.create_user(username=username,email=email,password=password)
      user.save()

      messages.success(request,"Account Created SuccessFully!Please login.")
      return redirect("/login")
   
   return render(request,'register.html')

def logoutUser(request):
    if request.method == "GET":
        logout(request)   # destroy user session
        messages.success(request, "Logged out successfully!")
        return redirect("/login")
    else:
        return redirect("/")


# Billing page

# def bill_page(request):
#     if request.user.is_anonymous:
#         return redirect("/login")

#     bill = request.session.get("bill", {})
#     grand_total = sum(item["total"] for item in bill.values())

#     categories = Category.objects.prefetch_related("items").all()

#     return render(request, "bill.html", {
#         "bill": bill,
#         "grand_total": grand_total,
#         "categories": categories,
#     })

# ===================== Bill Page =====================
def bill_page(request):
    if request.user.is_anonymous:
        return redirect("login")

    date = datetime.date.today()
    time = datetime.datetime.now().strftime("%H:%M:%S")
    categories = Category.objects.all()
    
    bill_data = get_bill_data(request.session)
    
    # Add images to billList
    for item_id, item in bill_data["bill"].items():
        try:
            food = FoodItem.objects.get(id=item_id)
            item["image"] = food.image.url if food.image else "/static/default_food.jpg"
        except FoodItem.DoesNotExist:
            item["image"] = "/static/default_food.jpg"

    return render(request, "bill.html", {
        "date": date,
        "time": time,
        "categories": categories,
        "billList": bill_data["bill"],
        "grand_total": bill_data["grand_total"],
    })


# ===================== Add Food Item Page =====================
def add_food_item(request):
    if request.method == "POST":
        form = FoodItemForm(request.POST, request.FILES)
        if form.is_valid():
            food_item = form.save()
            form = FoodItemForm(instance=food_item)
            return render(request, "add_food_item.html", {"form": form, "success": True})
    else:
        form = FoodItemForm()
    return render(request, "add_food_item.html", {"form": form})

# ===================== Category AJAX =====================
def items_ajax(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    items = category.items.all()
    items_list = []
    for it in items:
        items_list.append({
            "id": it.id,
            "name": it.name,
            "price": float(it.price),
            "image": it.image.url if it.image else "/static/default_food.jpg"
        })
    return JsonResponse({
        "items": items_list,
        "category": {"id": category.id, "name": category.name}
    })


@require_POST
def update_category_ajax(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    new_name = request.POST.get("name")
    if not new_name:
        return JsonResponse({"error": "Name required"}, status=400)

    category.name = new_name.strip()
    try:
        category.full_clean()
        category.save()
    except ValidationError as e:
        return JsonResponse({"error": e.message_dict}, status=400)

    return JsonResponse({"success": True, "id": category.id, "name": category.name})

@require_POST
def delete_category_ajax(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    category.delete()

    bill_data = get_bill_data(request.session)

    return JsonResponse({
        "success": True,
        "deleted_id": category_id,
        "bill_data": bill_data
    })

# ===================== Food AJAX =====================
@require_POST
def update_food_ajax(request, food_id):
    food = get_object_or_404(FoodItem, id=food_id)
    name = request.POST.get("name")
    price = request.POST.get("price")

    if name:
        food.name = name.strip()
    if price:
        try:
            food.price = float(price)
        except ValueError:
            return JsonResponse({"error": "Invalid price"}, status=400)

    try:
        food.full_clean()
        food.save()
    except ValidationError as e:
        return JsonResponse({"error": e.message_dict}, status=400)

    # Return updated data
    return JsonResponse({
        "success": True,
        "id": food.id,
        "name": food.name,
        "price": float(food.price),
        "bill_data": get_bill_data(request.session)
    })

@require_POST
def delete_food_ajax(request, food_id):
    food = get_object_or_404(FoodItem, id=food_id)

    # Delete food
    food.delete()

    # Refresh bill data after deletion
    bill_data = get_bill_data(request.session)

    return JsonResponse({
        "success": True,
        "deleted_id": food_id,
        "bill_data": bill_data
    })

# ===================== Bill Functions =====================
def get_bill_data(session):
    bill = {}
    grand_total = 0
    cart = session.get("bill", {})

    for food_id, qty in cart.items():
        try:
            food = FoodItem.objects.get(id=food_id)
            total = qty * food.price
            bill[food_id] = {
                "id": food.id,
                "name": food.name,
                "price": float(food.price),
                "qty": qty,
                "total": float(total),
            }
            grand_total += total
        except FoodItem.DoesNotExist:
            continue

    return {"bill": bill, "grand_total": float(grand_total)}

@require_POST
def add_to_bill(request, food_id):
    cart = request.session.get("bill", {})
    cart[str(food_id)] = cart.get(str(food_id), 0) + 1
    request.session["bill"] = cart
    
    return JsonResponse({
        "success": True,
        "bill_data": get_bill_data(request.session)
    })

@require_POST
def decrease_from_bill(request, food_id):
    cart = request.session.get("bill", {})
    if str(food_id) in cart:
        if cart[str(food_id)] > 1:
            cart[str(food_id)] -= 1
        else:
            del cart[str(food_id)]
        request.session["bill"] = cart
    
    return JsonResponse({
        "success": True,
        "bill_data": get_bill_data(request.session)
    })

@require_POST
def reset_bill(request):
    request.session["bill"] = {}
    
    return JsonResponse({
        "success": True,
        "bill_data": get_bill_data(request.session)
    })

def get_bill(request):
    return JsonResponse({
        "success": True,
        "bill_data": get_bill_data(request.session)
    })
