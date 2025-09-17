from django import forms
from .models import FoodItem, Category

class FoodItemForm(forms.ModelForm):
    new_category = forms.CharField(
        max_length=100,
        required=False,
        label="Or create new category"
    )

    class Meta:
        model = FoodItem
        fields = ["name", "price", "category", "image"]  # added image field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].required = False

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get("category")
        new_category = cleaned_data.get("new_category")

        if not category and not new_category:
            raise forms.ValidationError("Please select an existing category or add a new one.")

        return cleaned_data

    def save(self, commit=True):
        category = self.cleaned_data.get("category")
        new_category = self.cleaned_data.get("new_category")

        if not category and new_category:
            category, created = Category.objects.get_or_create(name=new_category)

        food_item = super().save(commit=False)
        food_item.category = category

        if commit:
            food_item.save()
        return food_item
    
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]

