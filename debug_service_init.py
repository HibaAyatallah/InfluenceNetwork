import os
import sys
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

from analysis.services.instagram_service import InstagramService, APIUnavailableError

try:
    print(f"DEBUG: settings.INSTALOADER_USER = {getattr(settings, 'INSTALOADER_USER', 'NOT SET')}")
    
    print("Attempting to initialize InstagramService...")
    service = InstagramService()
    print("InstagramService initialized successfully.")
    
    # Check if logged in
    print(f"DEBUG: service.loader.context.is_logged_in = {service.loader.context.is_logged_in}")
    
except APIUnavailableError as e:
    print(f"CAUGHT EXPECTED ERROR: {e}")
except Exception as e:
    print(f"CAUGHT UNEXPECTED ERROR: {e}")
