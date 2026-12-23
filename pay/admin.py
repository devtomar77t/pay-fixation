from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from .models import Commission, Level, Employee, Event

class Events(admin.TabularInline):
    model, extra = Event, 3

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display, inlines, search_fields = ("name", "code", "view"), [Events], ("name", "code")
    def view(self, o): return format_html('<a href="{}">Show pay</a>', reverse("ledger", args=[o.pk]))

@admin.register(Level)
class LevelAdmin(admin.ModelAdmin):
    list_display, list_filter, search_fields = ("name", "commission", "step"), ["commission"], ["name"]

admin.site.register(Commission)
