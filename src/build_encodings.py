#!/usr/bin/env python3
"""
Build face encodings from dataset images
"""

import os
import pickle
import face_recognition
import cv2
from pathlib import Path
import config

def load_images_from_dataset():
    """
    Load all images from dataset directory
    Returns: dict with name as key and list of image paths as value
    """
    dataset_path = Path(config.DATASET_PATH)
    if not dataset_path.exists():
        print(f"Dataset path {dataset_path} does not exist!")
        return {}
    
    images_dict = {}
    
    for person_dir in dataset_path.iterdir():
        if person_dir.is_dir():
            person_name = person_dir.name
            image_paths = []
            
            # Get all image files (case-insensitive on Windows)
            # Using set() to remove duplicates from case-insensitive matching
            for ext in ['*.jpg', '*.jpeg', '*.png', '*.bmp']:
                # Add lowercase pattern
                image_paths.extend(list(person_dir.glob(ext)))
                # Add uppercase pattern (will be duplicate on Windows but filtered below)
                image_paths.extend(list(person_dir.glob(ext.upper())))
            
            # Remove duplicates (same file matched by both patterns on Windows)
            image_paths = list(set(image_paths))
            
            if image_paths:
                images_dict[person_name] = sorted(image_paths)  # Sort for consistent order
                print(f"Found {len(image_paths)} images for {person_name}")
            else:
                print(f"No images found for {person_name}")
    
    return images_dict

def generate_encodings():
    """
    Generate face encodings from dataset images
    """
    print("Loading images from dataset...")
    images_dict = load_images_from_dataset()
    
    if not images_dict:
        print("No images found in dataset!")
        return
    
    known_encodings = []
    known_names = []
    
    for person_name, image_paths in images_dict.items():
        print(f"\nProcessing {person_name}...")
        
        for image_path in image_paths:
            try:
                # Load image
                print(f"  Processing: {image_path.name}")
                image = cv2.imread(str(image_path))
                if image is None:
                    print(f"    Could not load image: {image_path}")
                    continue
                
                # Convert BGR to RGB
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                
                # Find face locations
                face_locations = face_recognition.face_locations(rgb_image)
                
                if len(face_locations) == 0:
                    print(f"    No face found in {image_path.name}")
                    continue
                
                if len(face_locations) > 1:
                    print(f"    Multiple faces found in {image_path.name}, using first one")
                
                # Generate encoding for the first face found
                face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
                
                if len(face_encodings) > 0:
                    known_encodings.append(face_encodings[0])
                    known_names.append(person_name)
                    print(f"    ✓ Encoding generated for {person_name}")
                else:
                    print(f"    Could not generate encoding for {image_path.name}")
                    
            except Exception as e:
                print(f"    Error processing {image_path}: {str(e)}")
    
    # Save encodings
    if known_encodings:
        print(f"\nSaving {len(known_encodings)} encodings...")
        
        # Ensure encodings directory exists
        encodings_dir = Path(config.ENCODINGS_PATH).parent
        encodings_dir.mkdir(exist_ok=True)
        
        data = {
            "encodings": known_encodings,
            "names": known_names
        }
        
        with open(config.ENCODINGS_PATH, "wb") as f:
            pickle.dump(data, f)
        
        print(f"✓ Encodings saved to {config.ENCODINGS_PATH}")
        
        # Print summary
        unique_names = set(known_names)
        print(f"\nSummary:")
        print(f"  Total encodings: {len(known_encodings)}")
        print(f"  Unique people: {len(unique_names)}")
        for name in unique_names:
            count = known_names.count(name)
            print(f"    {name}: {count} encoding(s)")
    else:
        print("No encodings generated!")

def main():
    """Main function"""
    print("=== Face Recognition Encoding Builder ===")
    print(f"Dataset path: {config.DATASET_PATH}")
    print(f"Output path: {config.ENCODINGS_PATH}")
    
    generate_encodings()
    
    print("\nDone!")

if __name__ == "__main__":
    main()
