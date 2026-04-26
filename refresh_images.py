"""
Script to refresh all influencers and download their post images.
Run with: python manage.py shell < refresh_images.py
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

from analysis.models import Influenceur, Publication
from analysis.services.instagram_service import InstagramService
from django.conf import settings
import requests

def download_post_image(url, shortcode):
    """Download a post image and save locally."""
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            filename = f"influencers/post_{shortcode}.jpg"
            path = os.path.join(settings.MEDIA_ROOT, 'influencers')
            os.makedirs(path, exist_ok=True)
            
            full_path = os.path.join(settings.MEDIA_ROOT, filename)
            with open(full_path, 'wb') as f:
                f.write(response.content)
            
            return f"/media/{filename}"
    except Exception as e:
        print(f"  Error downloading: {e}")
    return None

def refresh_all_images():
    """Refresh images for all influencers."""
    service = InstagramService()
    influencers = Influenceur.nodes.all()
    
    print(f"Found {len(influencers)} influencers to process")
    
    for inf in influencers:
        print(f"\n--- Processing: {inf.nom} (@{inf.username_insta}) ---")
        
        try:
            # Fetch fresh profile data
            profile = service.fetch_profile(inf.username_insta)
            
            # Download and save post images
            for post in profile.recent_posts:
                shortcode = post.get('shortcode', '')
                image_url = post.get('image_url', '')
                
                if shortcode and image_url:
                    # Check if publication exists
                    existing_pubs = list(Publication.nodes.filter(id_post=shortcode))
                    
                    if existing_pubs:
                        pub = existing_pubs[0]
                        # Download image if not local
                        if pub.photo_url and '/media/' not in pub.photo_url:
                            local_url = download_post_image(image_url, shortcode)
                            if local_url:
                                pub.photo_url = local_url
                                pub.save()
                                print(f"  Updated: {shortcode}")
                    else:
                        # Create new publication
                        local_url = download_post_image(image_url, shortcode)
                        pub = Publication(
                            id_post=shortcode,
                            titre=post.get('caption', '')[:200] if post.get('caption') else '',
                            photo_url=local_url or image_url,
                            nombre_likes=post.get('likes', 0)
                        ).save()
                        inf.publications.connect(pub)
                        print(f"  Added: {shortcode}")
                        
        except Exception as e:
            print(f"  Error: {e}")
    
    print("\n=== Done! ===")

if __name__ == "__main__":
    refresh_all_images()
