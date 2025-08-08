#!/usr/bin/env python3
"""
Asterisk AMI Connection Module
اتصال به Asterisk Manager Interface
"""

import os
import time
from decouple import config
from asterisk.ami import AMIClient
from datetime import datetime

class AsteriskAMIConnection:
    def __init__(self):
        self.host = config('AMI_HOST')
        self.port = config('AMI_PORT', cast=int)
        self.username = config('AMI_USERNAME')
        self.password = config('AMI_PASSWORD')
        self.client = None
        
    def connect(self):
        try:
            print(f"[{self._get_timestamp()}] در حال اتصال به AMI...")
            print(f"Host: {self.host}:{self.port}")
            print(f"Username: {self.username}")
            
            self.client = AMIClient(
                address=self.host,
                port=self.port
            )
            # Login i AMI
            self.client.login(
                username=self.username,
                secret=self.password
            )
            
            print(f"[{self._get_timestamp()}] اتصال به AMI موفقیت‌آمیز بود!")
            return True
            
        except Exception as e:
            print(f"[{self._get_timestamp()}] خطا در اتصال به AMI: {e}")
            return False
    
    def disconnect(self):
        if self.client:
            try:
                self.client.logoff()
                print(f"[{self._get_timestamp()}] اتصال AMI قطع شد")
            except Exception as e:
                print(f"[{self._get_timestamp()}] خطا در قطع اتصال: {e}")
    
    def is_connected(self):
        return self.client is not None
    
    def _get_timestamp(self):
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def test_connection():
    ami = AsteriskAMIConnection()
    
    if ami.connect():
        print("✅ اتصال موفقیت‌آمیز!")
        
        print("⏳ در حال نگه‌داری اتصال برای ۵ ثانیه...")
        time.sleep(5)
        
        ami.disconnect()
        print("✅ تست کامل شد!")
    else:
        print("❌ اتصال ناموفق!")


if __name__ == "__main__":
    test_connection()