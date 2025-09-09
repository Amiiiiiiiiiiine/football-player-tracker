# src/downloader/youtube_downloader.py

import yt_dlp
import os

class YouTubeDownloader:
    def __init__(self, output_dir="data/raw"):
        self.output_dir = output_dir
        # Créer le dossier s'il n'existe pas
        os.makedirs(output_dir, exist_ok=True)
    
    def download_video(self, url, max_quality="720p"):
        """
        Télécharge une vidéo YouTube
        Args:
            url: URL de la vidéo YouTube
            max_quality: Qualité max (720p par défaut pour économiser l'espace)
        Returns:
            str: Chemin du fichier téléchargé
        """
        try:
            # Configuration yt-dlp
            ydl_opts = {
                'format': f'best[height<={max_quality[:-1]}]',  # 720p max
                'outtmpl': f'{self.output_dir}/%(title)s.%(ext)s',
                'noplaylist': True,
            }
            
            print(f"Téléchargement en cours...")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Récupérer les infos de la vidéo
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'video')
                duration = info.get('duration', 0)
                
                print(f"Titre: {title}")
                print(f"Durée: {duration//60}min {duration%60}s")
                
                # Télécharger
                ydl.download([url])
                
                # Construire le nom du fichier téléchargé
                filename = f"{title}.{info.get('ext', 'mp4')}"
                filepath = os.path.join(self.output_dir, filename)
                
                print(f"Téléchargement terminé: {filepath}")
                return filepath
                
        except Exception as e:
            print(f"Erreur lors du téléchargement: {e}")
            return None

# TEST DIRECT - Pas besoin de pytest
if __name__ == "__main__":
    # Test avec une vidéo courte
    downloader = YouTubeDownloader()
    
    # Remplace par l'URL de ton choix pour tester
    test_url = input("Entre l'URL YouTube à tester: ")
    
    if test_url:
        result = downloader.download_video(test_url)
        if result:
            print(f"✅ Test réussi! Fichier: {result}")
        else:
            print("❌ Test échoué!")
    else:
        print("Aucune URL fournie - test annulé")