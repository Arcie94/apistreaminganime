import requests
import sys
import webbrowser
import os
import time

# Konfigurasi URL API
# Default ke API Sanka Vollerei (public)
DEFAULT_BASE_URL = "https://www.sankavollerei.com" 

def check_connection(url):
    """Mengecek apakah Base URL valid dan bisa diakses."""
    print(f"Mengecek koneksi ke {url}...")
    try:
        # Coba endpoint search test
        test_url = f"{url}/anime/search/one%20piece"
        response = requests.get(test_url, timeout=10)
        if response.status_code == 200:
            print(f"Koneksi sukses ke {test_url}")
            return True
        else:
            print(f"Status Code: {response.status_code}")
            return False
    except Exception as e:
        print(f"Error checking connection: {e}")
        return False

def get_json(base_url, endpoint):
    try:
        # Normalisasi URL: hindari double slash // (kecuali http://)
        if base_url.endswith("/") and endpoint.startswith("/"):
            url = base_url + endpoint[1:]
        else:
            url = f"{base_url}{endpoint}"
            
        print(f"[DEBUG] Requesting: {url}")
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"\n[Error] Gagal mengambil data: {e}")
        return None

def search_anime(base_url, keyword):
    print(f"Mencari anime: {keyword}...")
    # Endpoint Sanka: /anime/search/:keyword
    data = get_json(base_url, f"/anime/search/{keyword}")
    
    if data and 'data' in data:
        # Struktur Sanka: data -> animeList
        if 'animeList' in data['data']:
            return data['data']['animeList']
        # Fallback struktur lain
        return data['data']
    return []

def get_anime_detail(base_url, slug):
    print(f"Mengambil detail anime: {slug}...")
    # Endpoint Sanka: /anime/anime/:slug
    data = get_json(base_url, f"/anime/anime/{slug}")
    if data and 'data' in data:
        return data['data']
    return data

def get_episode_stream(base_url, slug):
    print(f"Mengambil link stream episode: {slug}...")
    # Endpoint Sanka: /anime/episode/:slug
    data = get_json(base_url, f"/anime/episode/{slug}")
    if data and 'data' in data:
        return data['data']
    return data

def main():
    print("=== Anime Streamer (One Piece) ===")
    print(f"Menggunakan API: {DEFAULT_BASE_URL}")

    current_url = DEFAULT_BASE_URL
    
    # 1. Cari One Piece
    keyword = "One Piece"
    results = search_anime(current_url, keyword)
    
    if not results:
        print("Pencarian tidak menemukan hasil.")
        return

    # Pilih Anime
    print("\nHasil Pencarian:")
    for i, anime in enumerate(results):
        title = anime.get('title', 'No Title')
        print(f"{i+1}. {title}")
    
    choice = input("\nPilih nomor anime (default 1): ")
    try:
        idx = int(choice) - 1
    except ValueError:
        idx = 0
    
    if idx < 0 or idx >= len(results):
        print("Pilihan tidak valid.")
        return

    selected_anime = results[idx]
    # Sanka API uses 'animeId' as slug
    slug = selected_anime.get('animeId') or selected_anime.get('slug')
    
    if not slug:
         print("Gagal mendapatkan ID/slug anime.")
         return

    # 2. Ambil Detail
    detail = get_anime_detail(current_url, slug)
    if not detail:
        print("Gagal mengambil detail anime.")
        return

    print(f"\nJudul: {detail.get('title')}")
    
    # Sanka API returns 'episodeList'
    episodes = detail.get('episodeList', []) or detail.get('episodes', [])
    
    if not episodes:
        print("Tidak ada daftar episode ditemukan.")
        return

    print(f"Total Episode: {len(episodes)}")
    print("Daftar 5 Episode Terbaru (dari list):")
    # Biasanya list urut dari terbaru kalau di Sanka
    for i, ep in enumerate(episodes[:5]): 
         print(f"{i+1}. {ep.get('title') or ep.get('episode')}")

    ep_choice = input("\nMasukkan nomor urut dari list di atas untuk ditonton (1-5): ")
    try:
        ep_idx = int(ep_choice) - 1
        if 0 <= ep_idx < len(episodes):
            selected_ep = episodes[ep_idx]
        else:
            print("Pilihan luar jangkauan.")
            return
    except ValueError:
        print("Input tidak valid.")
        return

    # Sanka API uses 'episodeId'
    ep_slug = selected_ep.get('episodeId') or selected_ep.get('slug')
    
    # 3. Ambil Stream
    stream_data = get_episode_stream(current_url, ep_slug)
    if not stream_data: return

    # Cek Sanka Stream
    link_to_play = stream_data.get('defaultStreamingUrl')
    
    # Fallback
    if not link_to_play:
        link_to_play = stream_data.get('stream_link') or stream_data.get('url')

    if link_to_play:
        print(f"\nMembuka Stream URL: {link_to_play}")
        webbrowser.open(link_to_play)
    else:
        print("\nLink langsung tidak ditemukan otomatis. Berikut data raw stream:")
        print(stream_data)

if __name__ == "__main__":
    main()
