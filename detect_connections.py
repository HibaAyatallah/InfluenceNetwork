"""
Smart connection detection - skips already-checked pairs and saves progress.
Run with: py detect_connections.py
Or trigger via refresh button in the app.
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

from analysis.models import Influenceur
import instaloader
import time

def detect_connections_smart(force_refresh=False):
    """
    Detect connections between tracked influencers.
    Only checks pairs that haven't been checked before.
    Set force_refresh=True to re-check all pairs.
    """
    
    all_influencers = list(Influenceur.nodes.all())
    print(f"\n=== Smart Connection Detection ===")
    print(f"Found {len(all_influencers)} influencers")
    
    if len(all_influencers) < 2:
        print("Need at least 2 influencers.")
        return {"checked": 0, "connections": 0, "skipped": 0}
    
    L = instaloader.Instaloader()
    
    stats = {"checked": 0, "connections": 0, "skipped": 0, "errors": 0}
    
    # Check each pair
    for inf_a in all_influencers:
        for inf_b in all_influencers:
            if inf_a.username_insta == inf_b.username_insta:
                continue
            
            # Skip if already checked (unless force refresh)
            if not force_refresh and inf_b in inf_a.checked_connections.all():
                stats["skipped"] += 1
                continue
            
            print(f"\nChecking: @{inf_a.username_insta} → @{inf_b.username_insta}")
            
            try:
                profile_a = instaloader.Profile.from_username(L.context, inf_a.username_insta)
                
                # Check if A follows B by looking through followees
                found = False
                count = 0
                for followee in profile_a.get_followees():
                    if followee.username.lower() == inf_b.username_insta.lower():
                        found = True
                        break
                    count += 1
                    if count >= 200:  # Limit to avoid rate limits
                        break
                
                # Mark as checked
                if inf_b not in inf_a.checked_connections.all():
                    inf_a.checked_connections.connect(inf_b)
                
                if found:
                    # Create connection if not exists
                    if inf_b not in inf_a.follows_influencer.all():
                        inf_a.follows_influencer.connect(inf_b)
                        print(f"  ✓ Connection found!")
                        stats["connections"] += 1
                    else:
                        print(f"  (already connected)")
                else:
                    print(f"  ✗ No connection")
                
                stats["checked"] += 1
                time.sleep(2)  # Rate limit protection
                
            except instaloader.exceptions.ConnectionException as e:
                print(f"  ⚠ Rate limited. Saving progress...")
                stats["errors"] += 1
                break  # Stop on rate limit, progress is saved
                
            except Exception as e:
                print(f"  ✗ Error: {e}")
                stats["errors"] += 1
                # Mark as checked anyway to avoid retrying failed profiles
                if inf_b not in inf_a.checked_connections.all():
                    inf_a.checked_connections.connect(inf_b)
                time.sleep(3)
    
    print(f"\n=== Results ===")
    print(f"Checked: {stats['checked']}")
    print(f"Connections found: {stats['connections']}")
    print(f"Skipped (already checked): {stats['skipped']}")
    print(f"Errors: {stats['errors']}")
    
    return stats


if __name__ == "__main__":
    import sys
    force = "--force" in sys.argv
    detect_connections_smart(force_refresh=force)
