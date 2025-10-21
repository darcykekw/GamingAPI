from django.shortcuts import render
from django.http import JsonResponse
import requests
import os

def api_demo(request):
    """Main API testing page"""
    return render(request, 'api_demo.html')

def rawg_api_demo(request):
    """RAWG API integration with search support"""
    api_key = os.getenv('RAWG_API_KEY')
    search_term = request.GET.get('search', '')
    
    if not api_key or api_key == "your_api_key_here":
        return JsonResponse({
            "success": False,
            "error": "API Key not configured. Get a free key from https://rawg.io/apidocs",
            "setup_required": True
        })
    
    try:
        params = {
            'key': api_key,
            'page_size': 6
        }
        
        if search_term:
            params['search'] = search_term
        else:
            params['ordering'] = '-rating'
        
        response = requests.get("https://api.rawg.io/api/games", params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        games = []
        for game in data['results']:
            games.append({
                'id': game['id'],
                'name': game['name'],
                'released': game.get('released', 'TBA'),
                'rating': game.get('rating', 0),
                'background_image': game.get('background_image', ''),
                'genres': [genre['name'] for genre in game.get('genres', [])],
                'platforms': [platform['platform']['name'] for platform in game.get('platforms', [])[:3]]
            })
        
        return JsonResponse({
            "success": True,
            "games": games,
            "total_results": data['count'],
            "search_term": search_term,
            "api_used": "RAWG API"
        })
        
    except requests.exceptions.RequestException as e:
        return JsonResponse({
            "success": False,
            "error": f"API Request failed: {str(e)}",
            "api_used": "RAWG API"
        })

def free_games_api(request):
    """Free games API integration"""
    try:
        response = requests.get("https://www.freetogame.com/api/games", timeout=10)
        response.raise_for_status()
        data = response.json()
        
        games = []
        for game in data[:10]:
            games.append({
                'id': game['id'],
                'title': game['title'],
                'genre': game['genre'],
                'platform': game['platform'],
                'publisher': game.get('publisher', 'Unknown'),
                'description': game['short_description'],
                'game_url': game['game_url'],
                'release_date': game.get('release_date', 'Unknown')
            })
        
        return JsonResponse({
            "success": True,
            "games": games,
            "total_available": len(data),
            "api_used": "FreeToGame API"
        })
        
    except requests.exceptions.RequestException as e:
        return JsonResponse({
            "success": False,
            "error": f"Free Games API failed: {str(e)}",
            "api_used": "FreeToGame API"
        })