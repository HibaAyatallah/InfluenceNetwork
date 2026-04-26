# analysis/services/instagram_service.py
"""
Instagram Service using Instaloader.
Fetches influencer profile data from public Instagram profiles and saves to Neo4j.
"""

import instaloader
import requests
import re
from dataclasses import dataclass

from typing import Optional
import os
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

def download_and_save_image(url: str, username: str) -> Optional[str]:
    """
    Downloads image from URL and saves it locally.
    Returns the relative MEDIA_URL path.
    """
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            # Create filename
            filename = f"influencers/{username}.jpg"
            # Ensure directory exists
            path = os.path.join(settings.MEDIA_ROOT, 'influencers')
            os.makedirs(path, exist_ok=True)
            
            full_path = os.path.join(settings.MEDIA_ROOT, filename)
            
            with open(full_path, 'wb') as f:
                f.write(response.content)
                
            return os.path.join(settings.MEDIA_URL, filename).replace('\\', '/')
    except Exception as e:
        print(f"Error downloading image: {e}")
        return None
    return None




# =============================================================================
# EXCEPTIONS
# =============================================================================

class InstagramAPIError(Exception):
    """Base exception for Instagram API errors."""
    pass


class UserNotFoundError(InstagramAPIError):
    """Raised when an Instagram user is not found."""
    pass


class RateLimitError(InstagramAPIError):
    """Raised when rate limit is exceeded."""
    pass


class APIUnavailableError(InstagramAPIError):
    """Raised when the service is unavailable."""
    pass


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class InstagramProfile:
    """Parsed Instagram profile data."""
    username: str
    full_name: str
    follower_count: int
    profile_pic_url: str
    user_id: str
    is_verified: bool = False
    bio: str = ""
    following_count: int = 0
    post_count: int = 0
    recent_posts: list = None  # List of dicts


# =============================================================================
# INSTAGRAM SERVICE (INSTALOADER)
# =============================================================================

class InstagramService:
    """
    Service for fetching Instagram profile data via Instaloader.
    
    Usage:
        service = InstagramService()
        profile = service.fetch_profile("cristiano")
        influencer = service.save_to_neo4j(profile)
    """
    
    def __init__(self):
        """Initialize Instaloader instance."""
        self.loader = instaloader.Instaloader()
        # Don't download anything, just fetch metadata
        self.loader.download_pictures = False
        self.loader.download_videos = False
        self.loader.download_video_thumbnails = False
        self.loader.download_geotags = False
        self.loader.download_comments = False
        self.loader.save_metadata = False
        # ✅ LOAD SESSION (SAFE & STABLE)
        insta_user = getattr(settings, 'INSTALOADER_USER', None)
        if insta_user:
            try:
                self.loader.load_session_from_file(insta_user)
            except FileNotFoundError:
                raise APIUnavailableError(
                    "Instagram session file not found. Please create it first."
                )
            except Exception as e:
                raise APIUnavailableError(
                    f"Failed to load Instagram session: {e}"
                )
    
    def fetch_profile(self, username: str) -> InstagramProfile:
        """
        Fetch Instagram profile data for a given username.
        """
        username = username.replace('@', '').strip().lower()
        
        if not username:
            raise InstagramAPIError("Username cannot be empty")
        
        try:
            # Fetch profile from Instagram
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            # Fetch recent posts (limit to 3)
            recent_posts = []
            try:
                print(f"DEBUG: Attempting to fetch posts for {username}...")
                posts = profile.get_posts()
                for post in posts:
                    if len(recent_posts) >= 3:
                        break
                    
                    print(f"DEBUG: Found post {post.shortcode}")
                    recent_posts.append({
                        'id_post': post.shortcode,
                        'titre': post.caption or "",
                        'photo_url': post.url,
                        'nombre_likes': post.likes,
                        'localisation': post.location.name if post.location else ""
                    })
                print(f"DEBUG: Total posts fetched: {len(recent_posts)}")
            except Exception as e:
                print(f"Error fetching posts via iterator for {username}: {e}")
                # Fallback: Try to get posts from profile metadata directly (avoids GraphQL query)
                try:
                    print("DEBUG: Attempting fallback to profile metadata...")
                    if hasattr(profile, '_node'):
                        timeline = profile._node.get('edge_owner_to_timeline_media', {})
                        edges = timeline.get('edges', [])
                        for edge in edges:
                            if len(recent_posts) >= 3:
                                break
                            node = edge.get('node', {})
                            if not node:
                                continue
                                
                            caption = ""
                            if 'edge_media_to_caption' in node and node['edge_media_to_caption']['edges']:
                                caption = node['edge_media_to_caption']['edges'][0]['node'].get('text', "")
                                
                            print(f"DEBUG: Found post via fallback {node.get('shortcode')}")
                            recent_posts.append({
                                'id_post': node.get('shortcode'),
                                'titre': caption,
                                'photo_url': node.get('display_url'),
                                'nombre_likes': node.get('edge_liked_by', {}).get('count', 0),
                                'localisation': node.get('location', {}).get('name', "") if node.get('location') else ""
                            })
                except Exception as fallback_error:
                    print(f"Fallback also failed: {fallback_error}")

            return InstagramProfile(
                username=profile.username,
                full_name=profile.full_name or profile.username,
                follower_count=profile.followers,
                profile_pic_url=profile.profile_pic_url,
                user_id=str(profile.userid),
                is_verified=profile.is_verified,
                bio=profile.biography or "",
                following_count=profile.followees,
                post_count=profile.mediacount,
                recent_posts=recent_posts
            )
            
        except instaloader.exceptions.ProfileNotExistsException:
            raise UserNotFoundError(f"User @{username} not found on Instagram")
        
        except instaloader.exceptions.ConnectionException as e:
            error_msg = str(e).lower()
            if 'rate' in error_msg or '429' in error_msg:
                raise RateLimitError("Instagram rate limit exceeded. Please wait a few minutes.")
            raise APIUnavailableError(f"Connection error: {str(e)}")
        
        except instaloader.exceptions.QueryReturnedBadRequestException:
            raise RateLimitError("Instagram blocked the request. Try again later.")
        
        except instaloader.exceptions.InstaloaderException as e:
            raise InstagramAPIError(f"Instaloader error: {str(e)}")
        
        except Exception as e:
            raise InstagramAPIError(f"Unexpected error: {str(e)}")
    


    def save_to_neo4j(self, profile: InstagramProfile, django_user_id: str) -> "Influenceur":
        """
        Save InstagramProfile to Neo4j as an Influenceur node.
        """
        # Import here to avoid circular imports
        from analysis.models import Influenceur, Publication
        
        # Determine photo_url: Try download -> Direct URL -> Placeholder
        photo_url = None
        
        if profile.profile_pic_url:
            local_url = download_and_save_image(profile.profile_pic_url, profile.username)
            if local_url:
                photo_url = local_url
            else:
                # Fallback to direct URL if download fails
                photo_url = profile.profile_pic_url
        
        # Final fallback
        if not photo_url:
            photo_url = "https://via.placeholder.com/150?text=No+Image"
            
        # Check if already exists FOR THIS USER
        influencer = None
        try:
            influencer = Influenceur.nodes.get(username_insta=profile.username, user_id=django_user_id)
        except Influenceur.DoesNotExist:
            # Fallback: Try to find by name to avoid unique constraint violation (scoped to user)
            try:
                influencer = Influenceur.nodes.get(nom=profile.full_name, user_id=django_user_id)
            except Influenceur.DoesNotExist:
                pass

        if influencer:
            # Update existing with latest data
            influencer.username_insta = profile.username # Ensure username is set
            influencer.nom = profile.full_name
            influencer.photo_url = photo_url
            influencer.id_compte = profile.user_id
            influencer.follower_count = profile.follower_count
            influencer.following_count = profile.following_count
            influencer.post_count = profile.post_count
            influencer.bio = profile.bio
            influencer.save()
        else:
            # Create new
            influencer = Influenceur(
                nom=profile.full_name,
                username_insta=profile.username,
                id_compte=profile.user_id,
                photo_url=photo_url,
                categorie='Instagram',
                follower_count=profile.follower_count,
                following_count=profile.following_count,
                post_count=profile.post_count,
                bio=profile.bio,
                user_id=django_user_id
            )
            influencer.save()

        # --- SAVE POSTS ---
        if profile.recent_posts:
            print(f"DEBUG: Saving {len(profile.recent_posts)} posts to Neo4j...")
            # Iterate and save posts
            for post_data in profile.recent_posts:
                try:
                    # Check if post exists
                    pub = Publication.nodes.get(id_post=post_data['id_post'])
                    # OPTIONAL: If we want to fix existing broken images, we can check and update here
                    if 'instagram' in pub.photo_url or 'cdn' in pub.photo_url or not pub.photo_url.startswith('/media'):
                         local_post_url = download_and_save_image(post_data['photo_url'], f"post_{post_data['id_post']}")
                         if local_post_url:
                             pub.photo_url = local_post_url
                             pub.save()
                             
                except Publication.DoesNotExist:
                    # Download post image locally
                    # We reuse download_and_save_image, passing a unique name derived from post ID
                    # This will save to media/influencers/post_{shortcode}.jpg
                    local_post_url = download_and_save_image(post_data['photo_url'], f"post_{post_data['id_post']}")
                    final_post_url = local_post_url if local_post_url else post_data['photo_url']

                    # Create new post
                    pub = Publication(
                        id_post=post_data['id_post'],
                        titre=post_data['titre'][:200], # Truncate title if too long
                        photo_url=final_post_url,
                        nombre_likes=post_data['nombre_likes'],
                        localisation=post_data['localisation']
                    ).save()
                
                # Ensure relationship exists
                if not influencer.publications.is_connected(pub):
                    influencer.publications.connect(pub)
                    print(f"DEBUG: Connected post {post_data['id_post']} to influencer.")
        else:
            print("DEBUG: No recent posts to save.")
        
        return influencer
    
    def fetch_and_save(self, username: str, django_user_id: str) -> "Influenceur":
        """
        Convenience method: fetch profile and save to Neo4j in one call.
        
        Args:
            username: Instagram username
            django_user_id: The ID of the Django user who owns this influencer
            
        Returns:
            Influenceur node instance
            
        Raises:
            InstagramAPIError subclasses for various error conditions
        """
        profile = self.fetch_profile(username)
        return self.save_to_neo4j(profile, django_user_id)
