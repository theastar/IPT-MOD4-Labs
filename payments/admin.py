from django.contrib import admin
from .models import SecurePayment


@admin.register(SecurePayment)
class SecurePaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'owner', 'card_last_four', 'created_at']
    readonly_fields = ['card_number_encrypted', 'card_last_four', 'created_at']
    search_fields = ['owner__username', 'card_last_four']
    ordering = ['-created_at']
