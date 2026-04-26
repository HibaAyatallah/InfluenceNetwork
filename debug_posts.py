
import os
import django
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

from analysis.services.instagram_service import InstagramService
from analysis.models import Influenceur

def inspect_db():
    print("\n--- DB Inspection ---")
    all_infs = Influenceur.nodes.all()
    print(f"Total Influencers: {len(all_infs)}")
    for inf in all_infs:
        pub_count = len(inf.publications.all())
        print(f"Influencer: '{inf.nom}' (User: {inf.username_insta}) | Posts Linked: {pub_count}")
        if pub_count > 0:
            for p in inf.publications.all():
                print(f"  -> Post: {p.titre[:20]}... ({p.id_post})")

    
    
def test_fetch(username="manal.wassila"):
    with open("debug_output.txt", "a") as f:
        f.write(f"\n--- Testing Fetch for {username} ---\n")
    try:
        service = InstagramService()
        with open("debug_output.txt", "a") as f:
            f.write("Service initialized.\n")
            
        profile = service.fetch_profile(username)
        
        with open("debug_output.txt", "a") as f:
            f.write(f"Profile fetched: {profile.username}\n")
            f.write(f"Post Count from Metadata: {profile.post_count}\n")
            f.write(f"Recent Posts List Size: {len(profile.recent_posts) if profile.recent_posts else 0}\n")
            
        if profile.recent_posts:
            for p in profile.recent_posts:
                with open("debug_output.txt", "a") as f:
                    f.write(f"  -> Found post: {p['id_post']}\n")
    except Exception as e:
        with open("debug_output.txt", "a") as f:
            f.write(f"Error fetching: {e}\n")
        print(f"Error fetching: {e}")

if __name__ == "__main__":
    # Clear file
    with open("debug_output.txt", "w") as f:
        f.write("Starting debug run\n")
        
    inspect_db()
    test_fetch()
