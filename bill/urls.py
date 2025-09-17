from django.contrib import admin
from django.urls import path
from bill import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Main Bill Page
    path("", views.bill_page, name="bill"),

    # Bill actions
    path("add/<int:food_id>/", views.add_to_bill, name="add_to_bill"),
    path("decrease/<int:food_id>/", views.decrease_from_bill, name="decrease_from_bill"),
    path("reset/", views.reset_bill, name="reset_bill"),
    path("bill/", views.get_bill, name="get_bill"),

    # Category AJAX
    path("items/<int:category_id>/", views.items_ajax, name="items_ajax"),
    path("category/update/<int:category_id>/", views.update_category_ajax, name="update_category_ajax"),
    path("category/delete/<int:category_id>/", views.delete_category_ajax, name="delete_category_ajax"),

    # Food AJAX
    path("food/update/<int:food_id>/", views.update_food_ajax, name="update_food_ajax"),
    path("food/delete/<int:food_id>/", views.delete_food_ajax, name="delete_food_ajax"),

    # Authentication
    path("login/", views.loginUser, name="login"),
    path("register/", views.registerUser, name="register"),
    path("logout/", views.logoutUser, name="logout"),

    # Add Food Item Page
    path("add-food/", views.add_food_item, name="add_food_item"),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)