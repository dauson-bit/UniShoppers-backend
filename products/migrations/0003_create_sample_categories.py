from django.db import migrations

def create_sample_categories(apps, schema_editor):
    Category = apps.get_model('products', 'Category')
    
    categories_data = [
        {'name': 'Electronics', 'description': 'Phones, laptops, tablets, and electronic accessories'},
        {'name': 'Books & Stationery', 'description': 'Textbooks, notebooks, pens, and academic materials'},
        {'name': 'Clothing & Fashion', 'description': 'Shirts, pants, shoes, and fashion accessories'},
        {'name': 'Sports & Recreation', 'description': 'Sports equipment, gym gear, and recreational items'},
        {'name': 'Home & Living', 'description': 'Furniture, decorations, and household items'},
        {'name': 'Health & Beauty', 'description': 'Cosmetics, skincare, and health products'},
        {'name': 'Food & Beverages', 'description': 'Snacks, drinks, and food items'},
        {'name': 'Transportation', 'description': 'Bicycles, car accessories, and transport items'},
        {'name': 'Services', 'description': 'Tutoring, repairs, and other services'},
        {'name': 'Other', 'description': 'Miscellaneous items not covered by other categories'},
    ]
    
    for category_data in categories_data:
        Category.objects.create(**category_data)

def reverse_sample_categories(apps, schema_editor):
    Category = apps.get_model('products', 'Category')
    Category.objects.all().delete()

class Migration(migrations.Migration):
    dependencies = [
        ('products', '0002_initial'),
    ]

    operations = [
        migrations.RunPython(create_sample_categories, reverse_sample_categories),
    ]
