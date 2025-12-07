from django.contrib import admin
from django.urls import path, include  # include नी import केले

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),  # api app URLs include केले
]
