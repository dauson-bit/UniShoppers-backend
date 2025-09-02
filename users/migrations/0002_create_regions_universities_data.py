from django.db import migrations, models
import django.db.models.deletion

def create_initial_data(apps, schema_editor):
    Region = apps.get_model('users', 'Region')
    University = apps.get_model('users', 'University')
    
    # Create regions
    regions_data = [
        {'name': 'Northern Region', 'code': 'northern'},
        {'name': 'Central Region', 'code': 'central'},
        {'name': 'Southern Region', 'code': 'southern'},
        {'name': 'Eastern Region', 'code': 'eastern'},
        {'name': 'Western Region', 'code': 'western'},
    ]
    
    regions = {}
    for region_data in regions_data:
        region = Region.objects.create(**region_data)
        regions[region_data['code']] = region
    
    # Create universities by region
    universities_data = [
        # Northern Region
        {'name': 'University of Dar es Salaam', 'region': regions['northern']},
        {'name': 'Ardhi University', 'region': regions['northern']},
        {'name': 'Muhimbili University of Health and Allied Sciences', 'region': regions['northern']},
        
        # Central Region
        {'name': 'University of Dodoma', 'region': regions['central']},
        {'name': 'Sokoine University of Agriculture', 'region': regions['central']},
        
        # Southern Region
        {'name': 'Mzumbe University', 'region': regions['southern']},
        {'name': 'Ruaha Catholic University', 'region': regions['southern']},
        
        # Eastern Region
        {'name': 'State University of Zanzibar', 'region': regions['eastern']},
        {'name': 'Zanzibar University', 'region': regions['eastern']},
        
        # Western Region
        {'name': 'St. Augustine University of Tanzania', 'region': regions['western']},
        {'name': 'Catholic University of Health and Allied Sciences', 'region': regions['western']},
    ]
    
    for university_data in universities_data:
        University.objects.create(**university_data)

def reverse_initial_data(apps, schema_editor):
    Region = apps.get_model('users', 'Region')
    University = apps.get_model('users', 'University')
    
    University.objects.all().delete()
    Region.objects.all().delete()

class Migration(migrations.Migration):
    dependencies = [
        ('users', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Region',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=50, unique=True)),
                ('code', models.CharField(max_length=20, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='University',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200)),
                ('region', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='universities', to='users.region')),
            ],
            options={
                'verbose_name_plural': 'Universities',
            },
        ),
        migrations.RunPython(create_initial_data, reverse_initial_data),
        migrations.RemoveField(
            model_name='customuser',
            name='region',
        ),
        migrations.AlterField(
            model_name='customuser',
            name='user_type',
            field=models.CharField(choices=[('buyer', 'Buyer'), ('seller', 'Seller')], max_length=10),
        ),
        migrations.AlterField(
            model_name='customuser',
            name='university',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='users', to='users.university'),
        ),
        migrations.AlterUniqueTogether(
            name='university',
            unique_together={('name', 'region')},
        ),
    ]
