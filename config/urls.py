from django.contrib import admin
from django.urls import path, include  

urlpatterns = [
    path('admin/', admin.site.write_url if hasattr(admin.site, 'write_url') else admin.site.urls),
    path('', include('lotto.urls')),   
]
