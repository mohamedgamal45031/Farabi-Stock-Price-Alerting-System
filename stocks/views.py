from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Stock, StockPrice
from .serializers import StockSerializer, StockDetailSerializer, StockPriceSerializer
from .services import StockDataService


class StockListView(generics.ListAPIView):
    """List all available stocks"""
    queryset = Stock.objects.filter(is_active=True)
    serializer_class = StockSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(symbol__icontains=search) | Q(name__icontains=search)
            )
        return queryset


class StockDetailView(generics.RetrieveAPIView):
    """Get detailed stock information with price history"""
    queryset = Stock.objects.filter(is_active=True)
    serializer_class = StockDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'symbol'


class StockPriceListView(generics.ListAPIView):
    """List stock prices for a specific stock"""
    serializer_class = StockPriceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        symbol = self.kwargs.get('symbol')
        stock = Stock.objects.get(symbol=symbol)
        return StockPrice.objects.filter(stock=stock).order_by('-timestamp')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def refresh_stock_data(request):
    """Manually refresh stock data for all predefined stocks"""
    try:
        service = StockDataService()
        updated_stocks = service.fetch_all_stock_data()
        return Response({
            'message': f'Successfully updated {len(updated_stocks)} stocks',
            'updated_stocks': updated_stocks
        })
    except Exception as e:
        return Response({
            'error': f'Failed to refresh stock data: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def stock_summary(request):
    """Get summary of all stocks"""
    total_stocks = Stock.objects.filter(is_active=True).count()
    recent_updates = StockPrice.objects.filter(
        created_at__gte=timezone.now() - timezone.timedelta(minutes=30)
    ).count()
    
    # Get top performers (stocks with recent price increases)
    top_performers = []
    for stock in Stock.objects.filter(is_active=True)[:5]:
        latest_prices = stock.prices.all()[:2]
        if len(latest_prices) >= 2:
            current_price = latest_prices[0].price
            previous_price = latest_prices[1].price
            change_percent = ((current_price - previous_price) / previous_price) * 100
            top_performers.append({
                'symbol': stock.symbol,
                'name': stock.name,
                'current_price': str(current_price),
                'change_percent': round(change_percent, 2)
            })
    
    return Response({
        'total_stocks': total_stocks,
        'recent_updates': recent_updates,
        'top_performers': sorted(top_performers, key=lambda x: x['change_percent'], reverse=True)[:5]
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_custom_stock(request):
    """Add a custom stock to monitor (admin only for now)"""
    if not request.user.is_staff:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    symbol = request.data.get('symbol', '').upper()
    name = request.data.get('name', '')
    
    if not symbol or not name:
        return Response({'error': 'Symbol and name are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    stock, created = Stock.objects.get_or_create(
        symbol=symbol,
        defaults={'name': name, 'is_active': True}
    )
    
    if created:
        # Try to fetch initial data
        try:
            service = StockDataService()
            service.fetch_stock_data(symbol)
            return Response({
                'message': f'Stock {symbol} added successfully',
                'stock': StockSerializer(stock).data
            })
        except Exception as e:
            # If data fetch fails, still keep the stock but mark as inactive
            stock.is_active = False
            stock.save()
            return Response({
                'warning': f'Stock {symbol} added but data fetch failed: {str(e)}',
                'stock': StockSerializer(stock).data
            })
    else:
        return Response({'message': f'Stock {symbol} already exists'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def stock_price_history(request, symbol):
    """Get price history for a specific stock with date range"""
    try:
        stock = Stock.objects.get(symbol=symbol)
        
        # Get query parameters for date filtering
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timezone.timedelta(days=days)
        
        prices = StockPrice.objects.filter(
            stock=stock,
            timestamp__gte=start_date
        ).order_by('-timestamp')
        
        serializer = StockPriceSerializer(prices, many=True)
        return Response({
            'stock': StockSerializer(stock).data,
            'price_history': serializer.data,
            'period_days': days
        })
    except Stock.DoesNotExist:
        return Response({'error': 'Stock not found'}, status=status.HTTP_404_NOT_FOUND)
