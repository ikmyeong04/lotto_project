from django.contrib import admin
from django.urls import path, include  # 👈 include 추가하기

urlpatterns = [
    path('admin/', admin.site.write_url if hasattr(admin.site, 'write_url') else admin.site.urls),
    path('', include('lotto.urls')),   # 👈 로또 웹사이트 주소 연결하기
]