
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # User authentication
    path('accounts/', include('django.contrib.auth.urls')),

    # Application dashboard
    path('', include('applications.urls')),
]
