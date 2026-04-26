"""
Fix broken post images by re-fetching influencers.
This deletes and re-adds influencers with broken images.
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

from analysis.models import Influenceur, Publication
from analysis.logic import fetch_and_save_insta_real
from django.conf import settings

def fix_influencer(username):
    """Delete and re-add an influencer to get fresh images."""
    print(f"\n=== Fixing @{username} ===")
    
    # Find existing
    try:
        old_inf = Influenceur.nodes.get(username_insta=username)
        print(f"Found: {old_inf.nom}")
        
        # Delete old publications and their images
        for pub in old_inf.publications.all():
            if pub.photo_url and '/media/' in pub.photo_url:
                filename = pub.photo_url.split('/media/')[-1]
                filepath = os.path.join(settings.MEDIA_ROOT, filename)
                if os.path.exists(filepath):
                    os.remove(filepath)
                    print(f"  Deleted image: {filename}")
            pub.delete()
        
        # Delete profile image
        if old_inf.photo_url and '/media/' in old_inf.photo_url:
            filename = old_inf.photo_url.split('/media/')[-1]
            filepath = os.path.join(settings.MEDIA_ROOT, filename)
            if os.path.exists(filepath):
                os.remove(filepath)
        
        old_inf.delete()
        print(f"  Deleted old node")
        
    except:
        print(f"  Not found, creating new")
    
    # Re-fetch fresh
    try:
        new_inf = fetch_and_save_insta_real(username)
        print(f"  Created: {new_inf.nom}")
        print(f"  Posts: {len(new_inf.publications.all())}")
        return True
    except Exception as e:
        print(f"  Error: {e}")
        return False

if __name__ == "__main__":
    # Fix Cristiano Ronaldo
    fix_influencer("cristiano")
    
    print("\n=== Done! Refresh the page to see updated images. ===")
