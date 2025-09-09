# src/downloader/video_splitter.py

import subprocess
import os
import json

class VideoSplitter:
    def __init__(self, output_dir="data/segments"):
        self.output_dir = output_dir
        # Créer le dossier s'il n'existe pas
        os.makedirs(output_dir, exist_ok=True)
    
    def get_video_duration(self, video_path):
        """Récupère la durée de la vidéo avec ffprobe"""
        try:
            cmd = [
                'ffprobe', '-v', 'quiet', '-print_format', 'json',
                '-show_format', video_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            data = json.loads(result.stdout)
            return float(data['format']['duration'])
        except:
            return None
    
    def split_video(self, video_path, initials, segment_duration=300):
        """
        Divise une vidéo en segments avec ffmpeg
        Args:
            video_path: Chemin vers la vidéo à diviser
            initials: Initiales pour le nommage (ex: "PSG")
            segment_duration: Durée de chaque segment en secondes (300s = 5min)
        Returns:
            list: Liste des chemins des segments créés
        """
        try:
            print(f"Chargement de la vidéo: {video_path}")
            
            # Créer un dossier spécifique pour cette vidéo
            base_name = os.path.splitext(os.path.basename(video_path))[0]
            video_output_dir = os.path.join(self.output_dir, base_name)
            os.makedirs(video_output_dir, exist_ok=True)
            print(f"Dossier créé: {video_output_dir}")
            
            # Récupérer la durée
            total_duration = self.get_video_duration(video_path)
            if not total_duration:
                print("Impossible de lire la durée de la vidéo")
                return []
            
            print(f"Durée totale: {total_duration//60:.0f}min {total_duration%60:.0f}s")
            print(f"Division en segments de {segment_duration//60}min...")
            
            segments_created = []
            
            # Calculer le nombre de segments - NOUVELLE LOGIQUE SIMPLE
            num_segments = int(total_duration // segment_duration)
            
            # S'il reste quelque chose (même 1 seconde), on fait un segment supplémentaire
            if total_duration % segment_duration > 0:
                num_segments += 1
            
            # Créer tous les segments sans exception
            for i in range(num_segments):
                start_time = i * segment_duration
                end_time = min((i + 1) * segment_duration, total_duration)
                
                # Créer le nom avec le nouveau format: 01_PSG_00-05.mp4
                start_min = int(start_time // 60)
                end_min = int(end_time // 60)
                segment_name = f"{i+1:02d}_{initials}_{start_min:02d}-{end_min:02d}.mp4"
                segment_path = os.path.join(video_output_dir, segment_name)
                
                segment_duration_actual = end_time - start_time
                print(f"Création segment {i+1}/{num_segments}: {start_time//60:.0f}min-{end_time//60:.0f}min ({segment_duration_actual:.0f}s)")
                
                # Commande ffmpeg pour extraire le segment
                cmd = [
                    'ffmpeg', '-i', video_path,
                    '-ss', str(start_time),
                    '-t', str(end_time - start_time),
                    '-c', 'copy',  # Copie sans réencodage (plus rapide)
                    '-y',  # Écraser si le fichier existe
                    segment_path
                ]
                
                # Exécuter la commande
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    segments_created.append(segment_path)
                    print(f"Segment créé: {segment_path}")
                else:
                    print(f"Erreur segment {i+1}: {result.stderr}")
            
            print(f"Division terminée! {len(segments_created)} segments créés")
            return segments_created
            
        except Exception as e:
            print(f"Erreur lors de la division: {e}")
            return []

# TEST DIRECT
if __name__ == "__main__":
    splitter = VideoSplitter()
    
    # Chercher la vidéo téléchargée dans data/raw
    raw_dir = "data/raw"
    if os.path.exists(raw_dir):
        videos = [f for f in os.listdir(raw_dir) if f.endswith(('.mp4', '.mkv', '.avi'))]
        
        if videos:
            print("Vidéos disponibles:")
            for i, video in enumerate(videos):
                print(f"{i+1}. {video}")
            
            choice = input(f"Choisis une vidéo (1-{len(videos)}): ")
            try:
                video_index = int(choice) - 1
                video_path = os.path.join(raw_dir, videos[video_index])
                
                # Demander les initiales
                initials = input("Entre les initiales du match (ex: PSG): ").strip().upper()
                if not initials:
                    initials = "VID"
                
                # Diviser en segments de 5 minutes
                segments = splitter.split_video(video_path, initials)
                
                if segments:
                    print(f"Test réussi! {len(segments)} segments créés dans data/segments/")
                else:
                    print("Test échoué!")
                    
            except (ValueError, IndexError):
                print("Choix invalide!")
        else:
            print("Aucune vidéo trouvée dans data/raw/")
    else:
        print("Dossier data/raw/ introuvable!")