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
- Downloads video files separately from the dataset hub
- Creates manifest.json of downloaded videos
"""

import json
import os
import sys
import random
from pathlib import Path
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

from datasets import load_dataset
from huggingface_hub import hf_hub_download, list_repo_files

REPO_ID = "blind-assist/walk-train"
GROUND_TRUTH_FILE = "fine_grained_labels.json"
RANDOM_SEED = 42

def get_video_files_in_repo(repo_id):
    """Get list of all video files in the repository."""
    try:
        all_files = list_repo_files(repo_id, repo_type="dataset")
        video_files = [f for f in all_files if f.endswith('.mp4')]
        return {Path(f).name: f for f in video_files}  # Map filename to full path
    except Exception as e:
        print(f"⚠️ Could not list repo files: {e}")
        return {}

def download_video(repo_id, video_path, local_dir, video_filename):
    """Download a single video file."""
    try:
        downloaded_path = hf_hub_download(
            repo_id=repo_id,
            filename=video_path,
            repo_type="dataset",
            local_dir=str(local_dir),
            local_dir_use_symlinks=False
        )
        return downloaded_path, video_filename, None
    except Exception as e:
        return None, video_filename, str(e)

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
        # Load the metadata dataset
        dataset = load_dataset(REPO_ID, split="train")
        total_available = len(dataset)
        print(f"✅ Found {total_available} entries in the dataset")
        
        # Debug: Print sample structure
        print(f"\n🔍 Dataset structure inspection:")
        sample = dataset[0]
        print(f"  Available keys: {list(sample.keys())}")
        for key in sample.keys():
            value = sample[key]
            if isinstance(value, str) and len(value) > 50:
                print(f"  {key}: '{value[:50]}...'")
            else:
                print(f"  {key}: {value}")
        print("")
        
        # Get list of video files in the repository
        print("📋 Listing video files in repository...")
        video_file_map = get_video_files_in_repo(REPO_ID)
        print(f"  Found {len(video_file_map)} video files in repo")
        
        # Limit samples if specified
        if max_samples and max_samples < total_available:
            print(f"\n🎯 Limiting to {max_samples} samples (stratified by danger level)")
            
            random.seed(RANDOM_SEED)
            
            # Group by danger level
            danger_groups = {'High': [], 'Mid': [], 'Low': []}
            for idx in range(len(dataset)):
                sample = dataset[idx]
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
            
            random.shuffle(selected_indices)
            selected_indices = selected_indices[:max_samples]
        else:
            selected_indices = list(range(total_available))
        
        print(f"📊 Will process {len(selected_indices)} samples")
        
        # Create directories
        videos_root = local_dir / "dataset"
        videos_root.mkdir(parents=True, exist_ok=True)
        
        # Collect samples and their video paths
        samples_to_download = []
        ground_truth_data = []
        
        print(f"\n📝 Collecting sample metadata...")
        for idx in tqdm(selected_indices, desc="Collecting"):
            sample = dataset[idx]
            
            # Get video filename
            video_filename = sample.get('file_name', sample.get('video_id', ''))
            if not video_filename:
                continue
            
            # Find the video path in the repo
            video_repo_path = video_file_map.get(video_filename)
            
            if video_repo_path:
                samples_to_download.append({
                    'idx': idx,
                    'sample': sample,
                    'video_filename': video_filename,
                    'video_repo_path': video_repo_path
                })
            
            # Build ground truth entry regardless of video availability
            area_type = sample.get('area_type', 'other')
            video_class = area_type.replace(' ', '_').lower() if area_type else 'other'
            
            gt_entry = {
                "video_path": f"dataset/{video_class}/{video_filename}",
                "video_id": sample.get('video_id', video_filename),
                "video": video_filename,
                "frame_path": sample.get('frame_path', ''),
                "weather_condition": sample.get('weather_condition', ''),
                "area_type": area_type,
                "danger_level": sample.get('danger_level', ''),
                "traffic_flow_rating": sample.get('traffic_flow_rating', ''),
                "summary": sample.get('summary', ''),
                "alert": sample.get('alter', sample.get('alert', ''))
            }
            ground_truth_data.append(gt_entry)
        
        print(f"\n🎥 Downloading {len(samples_to_download)} videos...")
        
        manifest = {}
        total_downloaded = 0
        failed_downloads = []
        
        # Download videos with progress bar
        for item in tqdm(samples_to_download, desc="Downloading"):
            sample = item['sample']
            video_filename = item['video_filename']
            video_repo_path = item['video_repo_path']
            
            # Determine target directory based on area_type
            area_type = sample.get('area_type', 'other')
            video_class = area_type.replace(' ', '_').lower() if area_type else 'other'
            
            class_dir = videos_root / video_class
            class_dir.mkdir(parents=True, exist_ok=True)
            
            target_path = class_dir / video_filename
            
            try:
                # Download video
                downloaded_path = hf_hub_download(
                    repo_id=REPO_ID,
                    filename=video_repo_path,
                    repo_type="dataset",
                    local_dir=str(local_dir / "hf_cache"),
                    local_dir_use_symlinks=False
                )
                
                # Copy/move to target location
                import shutil
                shutil.copy2(downloaded_path, target_path)
                
                # Update manifest
                relative_path = str(target_path.relative_to(local_dir))
                manifest[relative_path] = video_class
                total_downloaded += 1
                
            except Exception as e:
                failed_downloads.append((video_filename, str(e)))
        
        # Save manifest
        manifest_path = local_dir / "manifest.json"
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
        print(f"\n📝 Manifest saved to: {manifest_path}")
        
        # Update ground truth with actual downloaded videos
        downloaded_filenames = {Path(p).name for p in manifest.keys()}
        for gt in ground_truth_data:
            if gt['video'] not in downloaded_filenames:
                gt['video_path'] = ''  # Mark as not downloaded
        
        # Save ground truth
        gt_path = local_dir / GROUND_TRUTH_FILE
        with open(gt_path, 'w') as f:
            json.dump(ground_truth_data, f, indent=2)
        print(f"🧠 Ground truth saved to: {gt_path}")
        
        # Summary
        print(f"\n✅ Download complete!")
        print(f"  Videos downloaded: {total_downloaded}")
        print(f"  Ground truth entries: {len(ground_truth_data)}")
        
        if failed_downloads:
            print(f"\n⚠️ Failed downloads: {len(failed_downloads)}")
            for filename, error in failed_downloads[:5]:
                print(f"    {filename}: {error}")
            if len(failed_downloads) > 5:
                print(f"    ... and {len(failed_downloads) - 5} more")
        
        # Statistics
        if ground_truth_data:
            print("\n📊 Dataset Statistics:")
            
            danger_counts = {}
            for item in ground_truth_data:
                danger = item.get('danger_level', 'Unknown')
                danger_counts[danger] = danger_counts.get(danger, 0) + 1
            
            print(f"  By danger level:")
            for danger, count in sorted(danger_counts.items()):
                print(f"    {danger}: {count}")
        
        return manifest_path, gt_path
        
    except Exception as e:
        print(f"❌ Failed to download dataset: {e}")
        import traceback
        traceback.print_exc()
        raise

def main():
    """Main function to download the walk dataset."""
    if len(sys.argv) > 1:
        local_dir = Path(sys.argv[1])
    else:
        local_dir = Path("dataset")
    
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