# analysis/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import HttpResponseRedirect
from django.urls import reverse
from .models import Follower, Influenceur, Publication, Marque
from .logic import get_top_influenceurs, suggestion_followers_communs, get_influenceur_publications, fetch_instagram_data, calculer_scores_influence, fetch_and_save_insta_real
from .services.instagram_service import InstagramAPIError, UserNotFoundError, RateLimitError, APIUnavailableError
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login


class InfluenceurForm(forms.Form):
    nom = forms.CharField(max_length=100)
    categorie = forms.CharField(max_length=100, required=False)


def _count_nodes(node_cls):
    """Return a safe count for a neomodel NodeSet or a Python list.

    Some neomodel versions return NodeSet with a zero-arg .count(),
    others may return a plain list where len() should be used.
    """
    nodes = node_cls.nodes.all()
    # Try NodeSet.count() first, fall back to len()
    try:
        return nodes.count()
    except TypeError:
        return len(nodes)


# Helper local ou importé
def _count_nodes(model_class):
    return len(model_class.nodes.all())


# Signup view
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


class DashboardView(View):  # Public - no login required
    def get(self, request):
        
        if request.user.is_authenticated:
            user_id = str(request.user.id)
            
            # 1. Search Logic
            search_query = request.GET.get('q')
            if search_query:
                influencers = Influenceur.nodes.filter(nom__icontains=search_query, user_id=user_id)
                context = {
                    'search_results': influencers,
                    'search_query': search_query,
                    'is_search': True, 
                }
            else:
                try:
                    top_influencers = get_top_influenceurs(top_n=3, user_id=user_id)
                    recommendations = [] # suggestion_followers_communs uses complex Cypher, maybe skip or fix later
                    
                    influenceur_audit = None
                    publications_audit = []
                    # Just pick first one for audit if exists
                    first_inf = top_influencers[0][1] if top_influencers else None
                    if first_inf:
                        influenceur_audit, publications_audit = get_influenceur_publications(first_inf.nom)

                    scores_networkx = calculer_scores_influence(user_id=user_id)
                    status = request.GET.get('status')
                    
                    all_influenceurs = list(Influenceur.nodes.filter(user_id=user_id))
                    total_influenceurs = len(all_influenceurs)
                    total_reach = sum(inf.follower_count or 0 for inf in all_influenceurs)

                    context = {
                        'top_influencers': top_influencers,
                        'total_influenceurs': total_influenceurs,
                        'total_reach': total_reach,
                        'recommendations': recommendations,
                        'influenceur_audit_name': influenceur_audit.nom if influenceur_audit else "",
                        'publications_audit': publications_audit,
                        'influenceur_form': InfluenceurForm(),
                        'status_message': status,
                        'scores_networkx': scores_networkx,
                        'is_search': False,
                    }
                except Exception as e:
                    print(f"Neo4j Error: {e}")
                    context = {'error': str(e)}
        else:
            # Public view - empty or redirect
            context = {'is_search': False, 'total_influenceurs': 0}
            
        return render(request, 'analysis/dashboard.html', context)

    def post(self, request):
        """Handle create-influenceur form submission on the dashboard page."""
        if not request.user.is_authenticated:
             return redirect('login')
             
        form = InfluenceurForm(request.POST)
        if form.is_valid():
            nom = form.cleaned_data['nom']
            categorie = form.cleaned_data.get('categorie', '')
            user_id = str(request.user.id)
            try:
                # Check duplication for THIS user
                Influenceur.nodes.get(nom=nom, user_id=user_id)
                message = f"Influenceur {nom} existe déjà."
            except Exception:
                # Create with user_id
                Influenceur(nom=nom, categorie=categorie, user_id=user_id).save()
                message = f"Influenceur {nom} créé."
        else:
            message = "Données invalides pour la création d'influenceur."

        return HttpResponseRedirect(reverse('dashboard') + f'?status={message}')


def delete_follower(request, follower_nom):
    if request.method == 'POST':
        try:
            follower = Follower.nodes.get(nom=follower_nom)
            follower.delete()
            messages.success(request, f"Le follower {follower_nom} a été supprimé.")
        except Follower.DoesNotExist:
            messages.error(request, "Follower non trouvé.")
    return redirect('dashboard')
    
    # NOUVELLE VUE POUR LA CRÉATION/GESTION


# ... (Previous imports/code)

# NOUVELLE VUE : LISTE DES MARQUES
class BrandListView(View):
    def get(self, request):
        marques = Marque.nodes.all()
        return render(request, 'analysis/brands.html', {'marques': marques})





# Vue pour supprimer un influenceur
def delete_influenceur(request, influenceur_nom):
    import os
    from django.conf import settings
    
    if not request.user.is_authenticated:
        return redirect('login')
        
    try:
        # Trouver l'influenceur par son nom AND user_id
        inf = Influenceur.nodes.get(nom=influenceur_nom, user_id=str(request.user.id))
        
        # Delete profile image from disk if it's local
        if inf.photo_url and '/media/influencers/' in inf.photo_url:
            # Extract filename from URL
            filename = inf.photo_url.split('/media/influencers/')[-1]
            filepath = os.path.join(settings.MEDIA_ROOT, 'influencers', filename)
            if os.path.exists(filepath):
                os.remove(filepath)
        
        # Delete all publication images from disk
        publications = inf.publications.all()
        for pub in publications:
            if pub.photo_url and '/media/influencers/' in pub.photo_url:
                filename = pub.photo_url.split('/media/influencers/')[-1]
                filepath = os.path.join(settings.MEDIA_ROOT, 'influencers', filename)
                if os.path.exists(filepath):
                    os.remove(filepath)
            # Delete the publication node
            pub.delete()
        
        # Supprimer le nœud influenceur
        inf.delete()
        messages.success(request, f"{influenceur_nom} and all related images deleted successfully.")
    except Influenceur.DoesNotExist:
        messages.error(request, "Influencer not found.")
    except Exception as e:
        messages.error(request, f"Error deleting: {str(e)}")
    
    return redirect('all_influencers')

# NOUVELLE VUE POUR LA CRÉATION/GESTION

class CreationView(LoginRequiredMixin, View):
    def get(self, request):
        # Filter by user
        all_influenceurs = Influenceur.nodes.filter(user_id=str(request.user.id))
        return render(request, 'analysis/creation.html', {'all_influenceurs': all_influenceurs})

    def post(self, request):
        username = request.POST.get('username_insta', '').replace('@', '').strip()
        
        if not username:
            messages.error(request, "Veuillez entrer un nom d'utilisateur Instagram.")
            return redirect('creation')
        
        try:
            # Appel de l'API avec votre clé via la fonction logique
            influenceur = fetch_and_save_insta_real(username, str(request.user.id))
            messages.success(request, f"Influenceur {influenceur.nom} ajouté avec succès !")
            return redirect('dashboard')
            
        except UserNotFoundError:
            messages.error(request, f"Utilisateur @{username} introuvable sur Instagram.")
            return redirect('creation')
            
        except RateLimitError:
            messages.error(request, "Limite d'API atteinte. Veuillez réessayer dans quelques minutes.")
            return redirect('creation')
            
        except APIUnavailableError:
            messages.error(request, "Le service Instagram est temporairement indisponible. Réessayez plus tard.")
            return redirect('creation')
            
        except InstagramAPIError as e:
            messages.error(request, f"Erreur API Instagram: {str(e)}")
            return redirect('creation')
            
        except Exception as e:
            messages.error(request, f"Erreur inattendue: {str(e)}")
            return redirect('creation')


# NOUVELLE VUE POUR LA PAGE DE DÉTAIL
class DetailView(LoginRequiredMixin, View):
    def get(self, request, influenceur_nom):
        import os
        import requests
        from datetime import datetime, timedelta
        from django.conf import settings
        from .services.instagram_service import InstagramService
        from .models import InfluencerSnapshot
        
        try:
            user_id = str(request.user.id)
            # On récupère l'influenceur par son nom ET user_id
            influenceur = Influenceur.nodes.get(nom=influenceur_nom, user_id=user_id)
            
            # Try to refresh data from Instagram (silently fail if rate limited)
            try:
                service = InstagramService()
                profile = service.fetch_profile(influenceur.username_insta)
                
                # Update influencer stats
                influenceur.follower_count = profile.follower_count
                influenceur.following_count = profile.following_count
                influenceur.post_count = profile.post_count
                influenceur.save()
                
                # Get existing posts
                existing_posts = {p.id_post: p for p in influenceur.publications.all()}
                
                # Update/add posts
                total_likes = 0
                for post in profile.recent_posts:
                    shortcode = post.get('shortcode', '')
                    likes = post.get('likes', 0)
                    if likes > 0:
                        total_likes += likes
                    
                    if shortcode in existing_posts:
                        # Update likes for existing post
                        existing_posts[shortcode].nombre_likes = max(likes, 0)
                        existing_posts[shortcode].save()
                    elif shortcode:
                        # Download and create new post
                        image_url = post.get('image_url', '')
                        local_url = None
                        if image_url:
                            try:
                                response = requests.get(image_url, timeout=10)
                                if response.status_code == 200:
                                    filename = f"influencers/post_{shortcode}.jpg"
                                    path = os.path.join(settings.MEDIA_ROOT, 'influencers')
                                    os.makedirs(path, exist_ok=True)
                                    full_path = os.path.join(settings.MEDIA_ROOT, filename)
                                    with open(full_path, 'wb') as f:
                                        f.write(response.content)
                                    local_url = f"/media/{filename}"
                            except:
                                pass
                        
                        pub = Publication(
                            id_post=shortcode,
                            titre=post.get('caption', '')[:200] if post.get('caption') else '',
                            photo_url=local_url or image_url,
                            nombre_likes=max(likes, 0)
                        ).save()
                        influenceur.publications.connect(pub)
                
                # Create daily snapshot if none exists today
                today = datetime.now().date()
                snapshots = list(influenceur.snapshots.all())
                create_snapshot = True
                
                for snap in snapshots:
                    if snap.date and snap.date.date() == today:
                        create_snapshot = False
                        break
                
                if create_snapshot:
                    snapshot = InfluencerSnapshot(
                        follower_count=profile.follower_count,
                        following_count=profile.following_count,
                        post_count=profile.post_count,
                        total_likes=total_likes
                    ).save()
                    influenceur.snapshots.connect(snapshot)
                        
            except Exception as e:
                print(f"Could not refresh data: {e}")
            
            # Fetch publications and snapshots for template
            publications = list(influenceur.publications.all())
            snapshots = sorted(influenceur.snapshots.all(), key=lambda x: x.date if x.date else datetime.min)
            
            # Prepare chart data
            chart_labels = []
            chart_followers = []
            chart_likes = []
            for snap in snapshots[-30:]:  # Last 30 days
                if snap.date:
                    chart_labels.append(snap.date.strftime('%m/%d'))
                    chart_followers.append(snap.follower_count or 0)
                    chart_likes.append(snap.total_likes or 0)
            
            # Get network connections (unified - all connected influencers)
            connections = {}  # Use dict keyed by username to avoid hashable issues
            # Who this influencer follows
            for followed in influenceur.follows_influencer.all():
                connections[followed.username_insta] = followed
            # Who follows this influencer (only within user's scope)
            for other in Influenceur.nodes.filter(user_id=user_id):
                if other.username_insta != influenceur.username_insta:
                    if influenceur in other.follows_influencer.all():
                        connections[other.username_insta] = other
            
            return render(request, 'analysis/detail.html', {
                'influenceur': influenceur,
                'publications': publications,
                'chart_labels': chart_labels,
                'chart_followers': chart_followers,
                'chart_likes': chart_likes,
                'connections': list(connections.values()),
            })
        except Influenceur.DoesNotExist:
            return redirect('dashboard')



# NEW: Analytics View - Data Investigation Page
class AnalyticsView(LoginRequiredMixin, View):
    def get(self, request):
        try:
            user_id = str(request.user.id)
            all_influenceurs = list(Influenceur.nodes.filter(user_id=user_id))
            total_influenceurs = len(all_influenceurs)
            total_reach = sum(inf.follower_count or 0 for inf in all_influenceurs)
            
            # Get top influencers
            top_influencers = get_top_influenceurs(top_n=10, user_id=user_id)
            
            # Get influence scores
            scores_networkx = calculer_scores_influence(user_id=user_id)
            
            # Calculate category distribution
            categories = {}
            for inf in all_influenceurs:
                cat = inf.categorie or 'Uncategorized'
                categories[cat] = categories.get(cat, 0) + 1
            
            context = {
                'total_influenceurs': total_influenceurs,
                'total_reach': total_reach,
                'top_influencers': top_influencers,
                'scores_networkx': scores_networkx,
                'categories': categories,
                'all_influenceurs': all_influenceurs,
            }
        except Exception as e:
            print(f"Analytics Error: {e}")
            context = {
                'error': str(e),
                'total_influenceurs': 0,
                'total_reach': 0,
                'top_influencers': [],
                'scores_networkx': [],
                'categories': {},
                'all_influenceurs': [],
            }
        
        return render(request, 'analysis/analytics.html', context)


# NEW: Add Influencer View
class AddInfluencerView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'analysis/add_influencer.html')

    def post(self, request):
        username = request.POST.get('username_insta', '').replace('@', '').strip()
        categorie = request.POST.get('categorie', 'Instagram').strip()
        
        if not username:
            messages.error(request, "Please enter an Instagram username.")
            return redirect('add_influencer')
        
        try:
            influenceur = fetch_and_save_insta_real(username, str(request.user.id))
            # Update category if provided
            if categorie:
                influenceur.categorie = categorie
                influenceur.save()
            messages.success(request, f"Successfully added {influenceur.nom}!")
            return redirect('all_influencers')
            
        except UserNotFoundError:
            messages.error(request, f"User @{username} not found on Instagram.")
        except RateLimitError:
            messages.error(request, "API rate limit reached. Please try again later.")
        except APIUnavailableError:
            messages.error(request, "Instagram service is temporarily unavailable.")
        except InstagramAPIError as e:
            messages.error(request, f"Instagram API error: {str(e)}")
        except Exception as e:
            messages.error(request, f"Unexpected error: {str(e)}")
        
        return redirect('add_influencer')


# NEW: All Influencers View
class AllInfluencersView(LoginRequiredMixin, View):
    def get(self, request):
        all_influenceurs = list(Influenceur.nodes.filter(user_id=str(request.user.id)))
        # Sort by follower count descending
        all_influenceurs.sort(key=lambda x: x.follower_count or 0, reverse=True)
        
        context = {
            'all_influenceurs': all_influenceurs,
            'total_count': len(all_influenceurs),
        }
        return render(request, 'analysis/all_influencers.html', context)


# NEW: Network Graph View
class NetworkView(LoginRequiredMixin, View):
    def get(self, request):
        import json
        
        all_influenceurs = list(Influenceur.nodes.filter(user_id=str(request.user.id)))
        
        # Build nodes and links for D3.js
        nodes = []
        links = []
        processed_links = set()  # To avoid duplicate links
        
        for inf in all_influenceurs:
            nodes.append({
                'id': inf.username_insta,
                'name': inf.nom,
                'photo': inf.photo_url or 'https://via.placeholder.com/50',
                'followers': inf.follower_count or 0,
            })
            
            # Get connections (bidirectional - only show each pair once)
            for followed in inf.follows_influencer.all():
                link_key = tuple(sorted([inf.username_insta, followed.username_insta]))
                if link_key not in processed_links:
                    links.append({
                        'source': inf.username_insta,
                        'target': followed.username_insta,
                    })
                    processed_links.add(link_key)
        
        context = {
            'nodes_json': json.dumps(nodes),
            'links_json': json.dumps(links),
            'total_nodes': len(nodes),
            'total_links': len(links),
            'influencers': all_influenceurs,  # For dropdown
        }
        return render(request, 'analysis/network.html', context)


# NEW: Refresh connections endpoint
def refresh_connections(request):
    """AJAX endpoint to check for new connections between influencers."""
    from django.http import JsonResponse
    import instaloader
    import time
    
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
        
    all_influencers = list(Influenceur.nodes.filter(user_id=str(request.user.id)))
    
    if len(all_influencers) < 2:
        return JsonResponse({'checked': 0, 'connections': 0, 'message': 'Need at least 2 influencers'})
    
    L = instaloader.Instaloader()
    stats = {'checked': 0, 'connections': 0, 'skipped': 0, 'errors': 0}
    
    # Check each pair (only unchecked ones)
    for inf_a in all_influencers:
        for inf_b in all_influencers:
            if inf_a.username_insta == inf_b.username_insta:
                continue
            
            # Skip if already checked
            if inf_b in inf_a.checked_connections.all():
                stats['skipped'] += 1
                continue
            
            try:
                profile_a = instaloader.Profile.from_username(L.context, inf_a.username_insta)
                
                # Check if A follows B
                found = False
                count = 0
                for followee in profile_a.get_followees():
                    if followee.username.lower() == inf_b.username_insta.lower():
                        found = True
                        break
                    count += 1
                    if count >= 200:
                        break
                
                # Mark as checked
                if inf_b not in inf_a.checked_connections.all():
                    inf_a.checked_connections.connect(inf_b)
                
                if found and inf_b not in inf_a.follows_influencer.all():
                    inf_a.follows_influencer.connect(inf_b)
                    stats['connections'] += 1
                
                stats['checked'] += 1
                time.sleep(1)
                
            except Exception as e:
                stats['errors'] += 1
                # Mark as checked to avoid retrying
                if inf_b not in inf_a.checked_connections.all():
                    inf_a.checked_connections.connect(inf_b)
                # Stop on rate limit
                if 'rate' in str(e).lower() or 'connection' in str(e).lower():
                    break
    
    return JsonResponse({
        'checked': stats['checked'],
        'connections': stats['connections'],
        'skipped': stats['skipped'],
        'message': f"Found {stats['connections']} new connection(s)"
    })


# NEW: Manual add connection endpoint
def add_connection(request):
    """Manually add a bidirectional connection between two influencers."""
    from django.http import JsonResponse
    
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    
    username1 = request.POST.get('influencer1', '').strip()
    username2 = request.POST.get('influencer2', '').strip()
    
    if not username1 or not username2:
        return JsonResponse({'error': 'Please select two influencers'}, status=400)
    
    if username1 == username2:
        return JsonResponse({'error': 'Please select two different influencers'}, status=400)
    
    try:
        user_id = str(request.user.id)
        inf1 = Influenceur.nodes.get(username_insta=username1, user_id=user_id)
        inf2 = Influenceur.nodes.get(username_insta=username2, user_id=user_id)
        
        # Create bidirectional connection
        already_connected = False
        
        if inf2 not in inf1.follows_influencer.all():
            inf1.follows_influencer.connect(inf2)
        else:
            already_connected = True
            
        if inf1 not in inf2.follows_influencer.all():
            inf2.follows_influencer.connect(inf1)
        else:
            already_connected = already_connected and True
        
        if already_connected:
            return JsonResponse({'success': True, 'message': f'{inf1.nom} and {inf2.nom} were already connected'})
        
        return JsonResponse({'success': True, 'message': f'Connected {inf1.nom} ↔ {inf2.nom}'})
        
    except Influenceur.DoesNotExist:
        return JsonResponse({'error': 'Influencer not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# DELETE connection endpoint
def delete_connection(request):
    """Delete a connection between two influencers."""
    from django.http import JsonResponse
    
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    
    username1 = request.POST.get('influencer1', '').strip()
    username2 = request.POST.get('influencer2', '').strip()
    
    if not username1 or not username2:
        return JsonResponse({'error': 'Please select two influencers'}, status=400)
    
    try:
        user_id = str(request.user.id)
        inf1 = Influenceur.nodes.get(username_insta=username1, user_id=user_id)
        inf2 = Influenceur.nodes.get(username_insta=username2, user_id=user_id)
        
        # Remove bidirectional connection
        if inf2 in inf1.follows_influencer.all():
            inf1.follows_influencer.disconnect(inf2)
        if inf1 in inf2.follows_influencer.all():
            inf2.follows_influencer.disconnect(inf1)
        
        return JsonResponse({'success': True, 'message': f'Disconnected {inf1.nom} ↔ {inf2.nom}'})
        
    except Influenceur.DoesNotExist:
        return JsonResponse({'error': 'Influencer not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
