# src/detection/terrain_annotator.py

import cv2
import numpy as np
import os
import json

class TerrainAnnotator:
    def __init__(self, annotations_dir="data/annotations"):
        self.annotations_dir = annotations_dir
        os.makedirs(annotations_dir, exist_ok=True)
        
        self.points = []
        self.drawing = False
        self.current_frame = None
        self.display_frame = None
    
    def mouse_callback(self, event, x, y, flags, param):
        """Callback pour les clics de souris"""
        if event == cv2.EVENT_LBUTTONDOWN:
            # Ajouter un point
            self.points.append([x, y])
            print(f"Point ajouté: ({x}, {y}) - Total: {len(self.points)} points")
            
            # Redessiner
            self.update_display()
        
        elif event == cv2.EVENT_RBUTTONDOWN:
            # Clic droit = supprimer le dernier point
            if self.points:
                removed = self.points.pop()
                print(f"Point supprimé: {removed} - Reste: {len(self.points)} points")
                self.update_display()
    
    def update_display(self):
        """Met à jour l'affichage avec les points tracés"""
        self.display_frame = self.current_frame.copy()
        
        # Dessiner les points
        for i, point in enumerate(self.points):
            cv2.circle(self.display_frame, tuple(point), 5, (0, 255, 0), -1)
            cv2.putText(self.display_frame, str(i+1), 
                       (point[0]+10, point[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        # Dessiner les lignes entre points
        if len(self.points) > 1:
            for i in range(len(self.points)):
                start_point = tuple(self.points[i])
                end_point = tuple(self.points[(i+1) % len(self.points)])
                cv2.line(self.display_frame, start_point, end_point, (255, 0, 0), 2)
        
        # Afficher les instructions
        instructions = [
            "Clic gauche: Ajouter point",
            "Clic droit: Supprimer dernier point", 
            "ESPACE: Valider et sauvegarder",
            "S: Passer cette frame (skip)",
            "ESC: Annuler tout",
            f"Points: {len(self.points)}"
        ]
        
        for i, text in enumerate(instructions):
            cv2.putText(self.display_frame, text, (10, 30 + i*25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
        
        cv2.imshow('Tracage du terrain', self.display_frame)
    
    def annotate_frame(self, frame, frame_name="frame"):
        """Interface de traçage pour une frame"""
        self.current_frame = frame
        self.points = []
        
        print(f"\nTraçage du terrain pour: {frame_name}")
        print("Instructions:")
        print("- Clic gauche: Ajouter un point du contour")
        print("- Clic droit: Supprimer le dernier point")
        print("- ESPACE: Valider et sauvegarder")
        print("- S: Passer cette frame (gros plan, ralenti, etc.)")
        print("- ESC: Annuler tout")
        
        cv2.namedWindow('Tracage du terrain', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Tracage du terrain', 800, 600)
        cv2.setMouseCallback('Tracage du terrain', self.mouse_callback)
        
        self.update_display()
        
        while True:
            key = cv2.waitKey(1) & 0xFF
            
            if key == 32:  # ESPACE - Valider
                if len(self.points) >= 3:
                    # Sauvegarder l'annotation
                    annotation_file = os.path.join(self.annotations_dir, f"{frame_name}_mask.json")
                    mask_file = os.path.join(self.annotations_dir, f"{frame_name}_mask.png")
                    
                    # Sauvegarder les points
                    annotation_data = {
                        "frame_name": frame_name,
                        "points": self.points,
                        "frame_shape": frame.shape[:2]
                    }
                    
                    with open(annotation_file, 'w') as f:
                        json.dump(annotation_data, f, indent=2)
                    
                    # Créer et sauvegarder le masque
                    mask = self.create_mask(frame.shape[:2])
                    cv2.imwrite(mask_file, mask)
                    
                    print(f"Annotation sauvegardée: {annotation_file}")
                    print(f"Masque sauvegardé: {mask_file}")
                    
                    cv2.destroyAllWindows()
                    return self.points, mask
                else:
                    print("Il faut au moins 3 points pour créer un polygone!")
            
            elif key == ord('s') or key == ord('S'):  # S - Passer cette frame
                print("Frame ignorée - passage à la suivante")
                cv2.destroyAllWindows()
                return "skip", None
            
            elif key == 27:  # ESC - Annuler tout
                print("Annotation annulée")
                cv2.destroyAllWindows()
                return None, None
    
    def create_mask(self, frame_shape):
        """Crée un masque binaire à partir des points tracés"""
        mask = np.zeros(frame_shape, dtype=np.uint8)
        
        if len(self.points) >= 3:
            points_array = np.array(self.points, dtype=np.int32)
            cv2.fillPoly(mask, [points_array], 255)
        
        return mask
    
    def extract_sample_frames(self, video_path, num_samples=35):
        """Extrait quelques frames représentatives d'une vidéo"""
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Frames à des intervalles réguliers
        frame_indices = np.linspace(0, total_frames-1, num_samples, dtype=int)
        
        frames = []
        for i, frame_idx in enumerate(frame_indices):
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if ret:
                frames.append((frame, f"sample_{i+1}_frame_{frame_idx}"))
        
        cap.release()
        return frames

# TEST DIRECT
if __name__ == "__main__":
    annotator = TerrainAnnotator()
    
    # Chercher les segments
    segments_dir = "data/segments"
    
    if os.path.exists(segments_dir):
        segment_folders = [d for d in os.listdir(segments_dir) if os.path.isdir(os.path.join(segments_dir, d))]
        
        if segment_folders:
            print("Dossiers de segments disponibles:")
            for i, folder in enumerate(segment_folders):
                print(f"{i+1}. {folder}")
            
            folder_choice = input(f"Choisis un dossier (1-{len(segment_folders)}): ")
            try:
                folder_index = int(folder_choice) - 1
                selected_folder = os.path.join(segments_dir, segment_folders[folder_index])
                
                videos = [f for f in os.listdir(selected_folder) if f.endswith('.mp4')]
                
                if videos:
                    print(f"\nSegments dans {segment_folders[folder_index]}:")
                    for i, video in enumerate(videos):
                        print(f"{i+1}. {video}")
                    
                    video_choice = input(f"Choisis un segment (1-{len(videos)}): ")
                    video_index = int(video_choice) - 1
                    
                    video_path = os.path.join(selected_folder, videos[video_index])
                    
                    print(f"\nExtraction de frames représentatives...")
                    sample_frames = annotator.extract_sample_frames(video_path, num_samples=35)
                    
                    print(f"{len(sample_frames)} frames extraites pour annotation")
                    print("INFO: Tu vas annoter 35 frames - ça prendra environ 15-20 minutes")
                    input("Appuie sur Entrée pour commencer...")
                    
                    # Annoter chaque frame
                    annotated_count = 0
                    for frame, frame_name in sample_frames:
                        result, mask = annotator.annotate_frame(frame, frame_name)
                        
                        if result is None:
                            print("Annotation interrompue")
                            break
                        elif result == "skip":
                            print(f"Frame {frame_name} ignorée")
                            continue
                        else:
                            annotated_count += 1
                            print(f"Frame {frame_name} annotée avec {len(result)} points")
                    
                    print(f"\nAnnotation terminée! {annotated_count} frames annotées sur {len(sample_frames)}")
                    print("Fichiers sauvegardés dans data/annotations/")
                    
            except (ValueError, IndexError):
                print("Choix invalide!")
        else:
            print("Aucun dossier de segments trouvé!")
    else:
        print("Dossier data/segments/ introuvable!")