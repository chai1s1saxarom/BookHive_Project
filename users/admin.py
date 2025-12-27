from django.contrib import admin
from .models import UserProfile, Feedback

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'full_name', 'location', 'phone_number']
    search_fields = ['user__username', 'user__email', 'phone_number']

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['email', 'category', 'subject', 'status', 'created_at']
    list_filter = ['status', 'category', 'created_at']
    search_fields = ['email', 'subject', 'message']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['mark_as_completed', 'mark_as_in_progress']
    
    def mark_as_completed(self, request, queryset):
        queryset.update(status='completed')
        self.message_user(request, f"{queryset.count()} обращений отмечены как завершенные")
    
    def mark_as_in_progress(self, request, queryset):
        queryset.update(status='in_progress')
        self.message_user(request, f"{queryset.count()} обращений отмечены как в обработке")
    
    mark_as_completed.short_description = "Отметить как завершенные"
    mark_as_in_progress.short_description = "Отметить как в обработке"
