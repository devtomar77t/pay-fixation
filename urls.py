from django.contrib import admin
from django.urls import path
from django.views.generic import RedirectView
from pay.views import ledger
urlpatterns = [path("", RedirectView.as_view(url="/admin/pay/employee/")),
               path("ledger/<int:pk>/", ledger, name="ledger"), path("admin/", admin.site.urls)]
