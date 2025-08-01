#!/usr/bin/env python
"""
Simple test script to demonstrate the Stock Alerting System API
Run this after starting the Django server (python manage.py runserver)
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def test_api():
    print("🚀 Testing Stock Alerting System API")
    print("=" * 50)
    
    # Test user registration
    print("\n1. Testing User Registration...")
    register_data = {
        "email": "test@example.com",
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User",
        "password": "testpass123",
        "password_confirm": "testpass123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/register/", json=register_data)
        if response.status_code == 201:
            print("✅ User registration successful")
            auth_data = response.json()
            access_token = auth_data['access']
            print(f"   Access token: {access_token[:20]}...")
        else:
            print(f"❌ Registration failed: {response.status_code}")
            print(f"   Response: {response.text}")
            # Try login instead
            print("\n   Trying login...")
            login_data = {"email": "test@example.com", "password": "testpass123"}
            response = requests.post(f"{BASE_URL}/users/login/", json=login_data)
            if response.status_code == 200:
                print("✅ Login successful")
                auth_data = response.json()
                access_token = auth_data['access']
            else:
                print("❌ Login also failed, stopping test")
                return
    except requests.RequestException as e:
        print(f"❌ Connection error: {e}")
        return
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Test stock listing
    print("\n2. Testing Stock Listing...")
    try:
        response = requests.get(f"{BASE_URL}/stocks/", headers=headers)
        if response.status_code == 200:
            stocks = response.json()
            print(f"✅ Found {stocks['count']} stocks")
            if stocks['results']:
                first_stock = stocks['results'][0]
                print(f"   Example: {first_stock['symbol']} - {first_stock['name']}")
                stock_id = first_stock['id']
            else:
                print("❌ No stocks found")
                return
        else:
            print(f"❌ Stock listing failed: {response.status_code}")
            return
    except requests.RequestException as e:
        print(f"❌ Connection error: {e}")
        return
    
    # Test alert creation
    print("\n3. Testing Alert Creation...")
    alert_data = {
        "stock": stock_id,
        "alert_type": "threshold",
        "condition_type": "above",
        "target_price": "200.00",
        "email_notification": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/alerts/", json=alert_data, headers=headers)
        if response.status_code == 201:
            alert = response.json()
            print("✅ Alert created successfully")
            print(f"   Alert: {alert}")
            if 'id' in alert:
                alert_id = alert['id']
                print(f"   Alert ID: {alert_id}")
                if 'stock_details' in alert:
                    print(f"   Stock: {alert['stock_details']['symbol']}")
                print(f"   Condition: Price {alert['condition_type']} ${alert['target_price']}")
            else:
                print("   Alert data structure different than expected")
        else:
            print(f"❌ Alert creation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return
    except requests.RequestException as e:
        print(f"❌ Connection error: {e}")
        return
    
    # Test alert listing
    print("\n4. Testing Alert Listing...")
    try:
        response = requests.get(f"{BASE_URL}/alerts/", headers=headers)
        if response.status_code == 200:
            alerts = response.json()
            print(f"✅ Found {alerts['count']} alerts")
        else:
            print(f"❌ Alert listing failed: {response.status_code}")
    except requests.RequestException as e:
        print(f"❌ Connection error: {e}")
    
    # Test alert summary
    print("\n5. Testing Alert Summary...")
    try:
        response = requests.get(f"{BASE_URL}/alerts/summary/", headers=headers)
        if response.status_code == 200:
            summary = response.json()
            print("✅ Alert summary retrieved")
            print(f"   Total alerts: {summary['total_alerts']}")
            print(f"   Active alerts: {summary['active_alerts']}")
        else:
            print(f"❌ Alert summary failed: {response.status_code}")
    except requests.RequestException as e:
        print(f"❌ Connection error: {e}")
    
    # Test stock refresh
    print("\n6. Testing Stock Data Refresh...")
    try:
        response = requests.post(f"{BASE_URL}/stocks/actions/refresh/", headers=headers)
        if response.status_code == 200:
            result = response.json()
            print("✅ Stock data refresh successful")
            print(f"   Message: {result['message']}")
        else:
            print(f"❌ Stock refresh failed: {response.status_code}")
    except requests.RequestException as e:
        print(f"❌ Connection error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API Test Complete!")
    print("\nNext steps:")
    print("1. Visit http://localhost:8000/admin/ for admin interface")
    print("2. Configure .env file with real API keys for production")
    print("3. Start Celery worker and beat for background tasks")
    print("4. Set up email configuration for notifications")

if __name__ == "__main__":
    test_api()
