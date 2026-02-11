from django.contrib import admin
from .models import ActivityLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'user', 'action', 'details')
    list_filter = ('timestamp', 'action')
    search_fields = ('details', 'user__username')
    readonly_fields = ('user', 'action', 'details', 'timestamp')
