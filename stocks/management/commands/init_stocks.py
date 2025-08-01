from django.core.management.base import BaseCommand
from stocks.services import StockDataService


class Command(BaseCommand):
    help = 'Initialize stock data with predefined stocks'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--fetch-data',
            action='store_true',
            help='Also fetch initial price data for stocks',
        )
    
    def handle(self, *args, **options):
        self.stdout.write('Initializing stock data...')
        
        service = StockDataService()
        
        # Initialize stocks
        created_stocks = service.initialize_stocks()
        self.stdout.write(
            self.style.SUCCESS(f'Created {len(created_stocks)} new stocks: {created_stocks}')
        )
        
        # Optionally fetch initial data
        if options['fetch_data']:
            self.stdout.write('Fetching initial price data...')
            updated_stocks = service.fetch_all_stock_data()
            self.stdout.write(
                self.style.SUCCESS(f'Fetched data for {len(updated_stocks)} stocks: {updated_stocks}')
            )
        
        self.stdout.write(self.style.SUCCESS('Stock initialization completed!'))
