from django.urls import path
from . import views

app_name = 'stocks'

urlpatterns = [
    path('', views.StockListView.as_view(), name='stock-list'),
    path('<str:symbol>/', views.StockDetailView.as_view(), name='stock-detail'),
    path('<str:symbol>/prices/', views.StockPriceListView.as_view(), name='stock-prices'),
    path('<str:symbol>/history/', views.stock_price_history, name='stock-history'),
    path('actions/refresh/', views.refresh_stock_data, name='refresh-data'),
    path('actions/summary/', views.stock_summary, name='summary'),
    path('actions/add-stock/', views.add_custom_stock, name='add-stock'),
]
