from celery import shared_task
import logging
from .services import StockDataService

logger = logging.getLogger(__name__)


@shared_task
def fetch_all_stock_data():
    """Celery task to fetch stock data for all predefined stocks"""
    try:
        service = StockDataService()
        updated_stocks = service.fetch_all_stock_data()
        logger.info(f"Fetched data for {len(updated_stocks)} stocks: {updated_stocks}")
        return f"Updated {len(updated_stocks)} stocks"
    except Exception as e:
        logger.error(f"Error fetching stock data: {e}")
        return f"Error: {str(e)}"


@shared_task
def fetch_stock_data_for_symbol(symbol):
    """Celery task to fetch data for a specific stock symbol"""
    try:
        service = StockDataService()
        result = service.fetch_detailed_stock_data(symbol)
        if result:
            logger.info(f"Updated {symbol}: ${result.price}")
            return f"Updated {symbol}: ${result.price}"
        else:
            logger.warning(f"No data received for {symbol}")
            return f"No data for {symbol}"
    except Exception as e:
        logger.error(f"Error fetching data for {symbol}: {e}")
        return f"Error for {symbol}: {str(e)}"


@shared_task
def initialize_stock_data():
    """Celery task to initialize stock data"""
    try:
        service = StockDataService()
        created_stocks = service.initialize_stocks()
        logger.info(f"Initialized {len(created_stocks)} stocks")
        
        # Fetch initial data for all stocks
        updated_stocks = service.fetch_all_stock_data()
        logger.info(f"Fetched initial data for {len(updated_stocks)} stocks")
        
        return f"Initialized {len(created_stocks)} stocks and fetched data for {len(updated_stocks)}"
    except Exception as e:
        logger.error(f"Error initializing stock data: {e}")
        return f"Error: {str(e)}"
