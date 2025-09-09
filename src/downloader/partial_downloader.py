# src/downloader/partial_downloader.py

import yt_dlp
import os

class PartialDownloader:
    def __init__(self, output_dir="data/raw"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def download_partial_video(self, url, duration_minutes=45, max_quality="720p"):
        """
        Télécharge seulement les X premières minutes d'une vidéo YouTube
        Args:
            url: URL de la vidéo YouTube
            duration_minutes: Nombre de minutes à télécharger (45 par défaut)
            max_quality: Qualité max (720p par défaut)
        Returns:
            str: Chemin du fichier téléchargé
        """
        try:
            duration_seconds = duration_minutes * 60
            
            # Configuration yt-dlp avec limitation de durée
            ydl_opts = {
                'format': f'best[height<={max_quality[:-1]}]',
                'outtmpl': f'{self.output_dir}/%(title)s_first_{duration_minutes}min.%(ext)s',
                'noplaylist': True,
                # Option pour télécharger seulement une partie
                'download_ranges': yt_dlp.utils.download_range_func(None, [(0, duration_seconds)]),
            }
            
            print(f"Téléchargement des {duration_minutes} premières minutes...")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Récupérer les infos
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'video')
                total_duration = info.get('duration', 0)
                
                print(f"Titre: {title}")
                print(f"Durée totale: {total_duration//60}min {total_duration%60}s")
                print(f"Téléchargement: 0 → {duration_minutes}min")
                
                # Vérifier si la vidéo est assez longue
                if total_duration < duration_seconds:
                    print(f"⚠️ Attention: La vidéo ne fait que {total_duration//60}min")
                    print("Téléchargement de la vidéo complète...")
                
                # Télécharger
                ydl.download([url])
                
                # Construire le nom du fichier
                filename = f"{title}_first_{duration_minutes}min.{info.get('ext', 'mp4')}"
                filepath = os.path.join(self.output_dir, filename)
                
                print(f"✅ Téléchargement terminé: {filepath}")
                return filepath
                
        except Exception as e:
            print(f"❌ Erreur lors du téléchargement: {e}")
            return None

# TEST DIRECT
if __name__ == "__main__":
    downloader = PartialDownloader()
    
    print("=== TÉLÉCHARGEMENT PARTIEL ===")
    print("Télécharge seulement les 45 premières minutes d'un match")
    
    test_url = input("Entre l'URL YouTube du match: ")
    
    if test_url:
        # Demander la durée souhaitée
        try:
            duration = input("Durée en minutes (défaut: 45): ").strip()
            duration = int(duration) if duration else 45
        except:
            duration = 45
        
        result = downloader.download_partial_video(test_url, duration_minutes=duration)
        
        if result:
            print(f"🎉 Test réussi! Fichier: {result}")
            print(f"Prêt pour être divisé en segments de 5min !")
        else:
            print("❌ Test échoué!")
    else:
        print("Aucune URL fournie - test annulé")