# """
# Dataset downloader for blind-assist/walk-train.

# Features:
# - Downloads the complete walk-train dataset from HuggingFace
# - Preserves folder structure
# - Downloads all metadata and ground truth
# - Creates manifest.json of downloaded videos
# """

# import json
# import os
# import sys
# import time
# from pathlib import Path
# from tqdm import tqdm

# from datasets import load_dataset

# REPO_ID = "blind-assist/walk-train"
# GROUND_TRUTH_FILE = "fine_grained_labels.json"
# RANDOM_SEED = 42

# def download_walk_dataset(local_dir):
#     """
#     Downloads all videos and metadata from the walk-train dataset.
    
#     Args:
#         local_dir: Base directory to save the dataset
#     """
#     local_dir = Path(local_dir)
#     local_dir.mkdir(parents=True, exist_ok=True)
    
#     print(f"📂 Loading dataset from HuggingFace: {REPO_ID}")
    
#     try:
#         # Load the complete dataset
#         dataset = load_dataset(REPO_ID, split="train")
#         print(f"✅ Found {len(dataset)} videos in the dataset")
        
#         # Create subdirectories
#         videos_root = local_dir / "dataset"
#         videos_root.mkdir(parents=True, exist_ok=True)
        
#         manifest = {}
#         ground_truth_data = []
#         total_downloaded = 0
        
#         print(f"\n🎥 Downloading and processing videos...")
        
#         for idx, sample in enumerate(tqdm(dataset, desc="Processing")):
#             try:
#                 # Extract video data
#                 video_data = sample['video']
#                 video_id = sample['video_id']
                
#                 # Determine video class/category from area_type
#                 video_class = sample.get('area_type', 'other').replace(' ', '_').lower()
                
#                 # Create class directory
#                 class_dir = videos_root / video_class
#                 class_dir.mkdir(parents=True, exist_ok=True)
                
#                 # Save video file
#                 video_filename = video_id if video_id.endswith('.mp4') else f"{video_id}.mp4"
#                 video_path = class_dir / video_filename
                
#                 # Write video bytes to file
#                 with open(video_path, 'wb') as f:
#                     f.write(video_data['bytes'])
                
#                 # Update manifest
#                 relative_path = str(video_path.relative_to(local_dir))
#                 manifest[relative_path] = video_class
                
#                 # Build ground truth entry
#                 gt_entry = {
#                     "video_path": relative_path,
#                     "video_id": video_id,
#                     "frame_path": sample['frame_path'],
#                     "weather_condition": sample['weather_condition'],
#                     "area_type": sample['area_type'],
#                     "danger_level": sample['danger_level'],
#                     "traffic_flow_rating": sample['traffic_flow_rating'],
#                     "labels_descriptive": [
#                         sample['summary'],
#                         sample['alter']
#                     ],
#                     "summary": sample['summary'],
#                     "alert": sample['alter']
#                 }
                
#                 ground_truth_data.append(gt_entry)
#                 total_downloaded += 1
                
#             except Exception as e:
#                 print(f"\n⚠️ Failed to process video {idx}: {e}")
#                 continue
        
#         # Save manifest
#         manifest_path = local_dir / "manifest.json"
#         with open(manifest_path, 'w') as f:
#             json.dump(manifest, f, indent=2)
#         print(f"\n📝 Manifest saved to: {manifest_path}")
        
#         # Save ground truth
#         gt_path = local_dir / GROUND_TRUTH_FILE
#         with open(gt_path, 'w') as f:
#             json.dump(ground_truth_data, f, indent=2)
#         print(f"🧠 Ground truth saved to: {gt_path}")
        
#         print(f"\n✅ Download complete: {total_downloaded} videos")
        
#         # Print statistics
#         print("\n📊 Dataset Statistics:")
#         print(f"  Total videos: {total_downloaded}")
        
#         # Count by class
#         class_counts = {}
#         for _, cls in manifest.items():
#             class_counts[cls] = class_counts.get(cls, 0) + 1
        
#         print(f"\n  Videos by area type:")
#         for cls, count in sorted(class_counts.items()):
#             print(f"    {cls}: {count}")
        
#         # Count by danger level
#         danger_counts = {}
#         for item in ground_truth_data:
#             danger = item.get('danger_level', 'Unknown')
#             danger_counts[danger] = danger_counts.get(danger, 0) + 1
        
#         print(f"\n  Videos by danger level:")
#         for danger, count in sorted(danger_counts.items()):
#             print(f"    {danger}: {count}")
        
#         return manifest_path, gt_path
        
#     except Exception as e:
#         print(f"❌ Failed to download dataset: {e}")
#         raise

# def main():
#     """Main function to download the walk dataset."""
#     if len(sys.argv) > 1:
#         local_dir = Path(sys.argv[1])
#     else:
#         local_dir = Path("dataset")
    
#     local_dir.mkdir(parents=True, exist_ok=True)
    
#     download_walk_dataset(local_dir)
#     print("\n🏁 Dataset download completed.")

# if __name__ == "__main__":
#     main()






"""
Dataset downloader for blind-assist/walk-train.

Features:
- Downloads the complete walk-train dataset from HuggingFace
- Supports limiting dataset size for incremental training
- Preserves folder structure
- Downloads all metadata and ground truth
- Creates manifest.json of downloaded videos
"""

import json
import os
import sys
import time
import random
from pathlib import Path
from tqdm import tqdm

from datasets import load_dataset

REPO_ID = "blind-assist/walk-train"
GROUND_TRUTH_FILE = "fine_grained_labels.json"
RANDOM_SEED = 42

def download_walk_dataset(local_dir, max_samples=None):
    """
    Downloads videos and metadata from the walk-train dataset.
    
    Args:
        local_dir: Base directory to save the dataset
        max_samples: Maximum number of samples to download (None for all)
    """
    local_dir = Path(local_dir)
    local_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📂 Loading dataset from HuggingFace: {REPO_ID}")
    
    try:
        # Load the complete dataset
        dataset = load_dataset(REPO_ID, split="train")
        total_available = len(dataset)
        print(f"✅ Found {total_available} videos in the dataset")
        
        # Limit samples if specified
        if max_samples and max_samples < total_available:
            print(f"🎯 Limiting to {max_samples} samples (stratified by danger level)")
            
            # Stratified sampling to ensure balanced danger levels
            random.seed(RANDOM_SEED)
            
            # Group by danger level
            danger_groups = {'High': [], 'Mid': [], 'Low': []}
            for idx, sample in enumerate(dataset):
                danger = sample.get('danger_level', 'Low')
                if danger in danger_groups:
                    danger_groups[danger].append(idx)
                else:
                    danger_groups['Low'].append(idx)
            
            # Calculate samples per group
            selected_indices = []
            samples_per_group = max_samples // 3
            remainder = max_samples % 3
            
            for i, (danger, indices) in enumerate(danger_groups.items()):
                random.shuffle(indices)
                n_select = samples_per_group + (1 if i < remainder else 0)
                n_select = min(n_select, len(indices))
                selected_indices.extend(indices[:n_select])
                print(f"  {danger}: selecting {n_select} from {len(indices)}")
            
            # Shuffle selected indices
            random.shuffle(selected_indices)
            selected_indices = selected_indices[:max_samples]
        else:
            selected_indices = list(range(total_available))
        
        print(f"📊 Will download {len(selected_indices)} samples")
        
        # Create subdirectories
        videos_root = local_dir / "dataset"
        videos_root.mkdir(parents=True, exist_ok=True)
        
        manifest = {}
        ground_truth_data = []
        total_downloaded = 0
        
        print(f"\n🎥 Downloading and processing videos...")
        
        for idx in tqdm(selected_indices, desc="Processing"):
            try:
                sample = dataset[idx]
                
                # Extract video data
                video_data = sample['video']
                video_id = sample['video_id']
                
                # Determine video class/category from area_type
                video_class = sample.get('area_type', 'other').replace(' ', '_').lower()
                
                # Create class directory
                class_dir = videos_root / video_class
                class_dir.mkdir(parents=True, exist_ok=True)
                
                # Save video file
                video_filename = video_id if video_id.endswith('.mp4') else f"{video_id}.mp4"
                video_path = class_dir / video_filename
                
                # Write video bytes to file
                with open(video_path, 'wb') as f:
                    f.write(video_data['bytes'])
                
                # Update manifest
                relative_path = str(video_path.relative_to(local_dir))
                manifest[relative_path] = video_class
                
                # Build ground truth entry
                gt_entry = {
                    "video_path": relative_path,
                    "video_id": video_id,
                    "frame_path": sample['frame_path'],
                    "weather_condition": sample['weather_condition'],
                    "area_type": sample['area_type'],
                    "danger_level": sample['danger_level'],
                    "traffic_flow_rating": sample['traffic_flow_rating'],
                    "labels_descriptive": [
                        sample['summary'],
                        sample['alter']
                    ],
                    "summary": sample['summary'],
                    "alert": sample['alter']
                }
                
                ground_truth_data.append(gt_entry)
                total_downloaded += 1
                
            except Exception as e:
                print(f"\n⚠️ Failed to process video {idx}: {e}")
                continue
        
        # Save manifest
        manifest_path = local_dir / "manifest.json"
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
        print(f"\n📝 Manifest saved to: {manifest_path}")
        
        # Save ground truth
        gt_path = local_dir / GROUND_TRUTH_FILE
        with open(gt_path, 'w') as f:
            json.dump(ground_truth_data, f, indent=2)
        print(f"🧠 Ground truth saved to: {gt_path}")
        
        print(f"\n✅ Download complete: {total_downloaded} videos")
        
        # Print statistics
        print("\n📊 Dataset Statistics:")
        print(f"  Total videos: {total_downloaded}")
        
        # Count by class
        class_counts = {}
        for _, cls in manifest.items():
            class_counts[cls] = class_counts.get(cls, 0) + 1
        
        print(f"\n  Videos by area type:")
        for cls, count in sorted(class_counts.items()):
            print(f"    {cls}: {count}")
        
        # Count by danger level
        danger_counts = {}
        for item in ground_truth_data:
            danger = item.get('danger_level', 'Unknown')
            danger_counts[danger] = danger_counts.get(danger, 0) + 1
        
        print(f"\n  Videos by danger level:")
        for danger, count in sorted(danger_counts.items()):
            print(f"    {danger}: {count}")
        
        return manifest_path, gt_path
        
    except Exception as e:
        print(f"❌ Failed to download dataset: {e}")
        raise

def main():
    """Main function to download the walk dataset."""
    if len(sys.argv) > 1:
        local_dir = Path(sys.argv[1])
    else:
        local_dir = Path("dataset")
    
    # Get max samples (optional second argument)
    max_samples = None
    if len(sys.argv) > 2:
        try:
            max_samples = int(sys.argv[2])
            print(f"🎯 Dataset size limit: {max_samples} samples")
        except ValueError:
            print(f"⚠️ Invalid sample count: {sys.argv[2]}, downloading all")
    
    local_dir.mkdir(parents=True, exist_ok=True)
    
    download_walk_dataset(local_dir, max_samples)
    print("\n🏁 Dataset download completed.")

if __name__ == "__main__":
    main()