from django.contrib import admin
from .models import Stock, StockPrice


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    """Admin configuration for Stock"""
    list_display = ['symbol', 'name', 'exchange', 'sector', 'is_active', 'created_at']
    list_filter = ['is_active', 'exchange', 'sector', 'created_at']
    search_fields = ['symbol', 'name']
    ordering = ['symbol']
    readonly_fields = ['created_at', 'updated_at']
    
    actions = ['activate_stocks', 'deactivate_stocks']
    
    def activate_stocks(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} stocks were activated.')
    activate_stocks.short_description = "Activate selected stocks"
    
    def deactivate_stocks(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} stocks were deactivated.')
    deactivate_stocks.short_description = "Deactivate selected stocks"


@admin.register(StockPrice)
class StockPriceAdmin(admin.ModelAdmin):
    """Admin configuration for StockPrice"""
    list_display = ['stock', 'price', 'open_price', 'high_price', 'low_price', 'volume', 'timestamp']
    list_filter = ['stock', 'timestamp', 'created_at']
    search_fields = ['stock__symbol', 'stock__name']
    ordering = ['-timestamp']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        # Limit to recent prices for performance
        queryset = super().get_queryset(request)
        return queryset.select_related('stock')
