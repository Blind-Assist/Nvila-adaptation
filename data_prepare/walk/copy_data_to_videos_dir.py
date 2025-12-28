"""
Copy all videos to a single videos directory.

This script consolidates all videos from their category subdirectories
into a single flat videos directory for easier access during training.
"""

import os
import shutil
import sys

def copy_videos_to_folder(source_root, target_videos_dir):
    """
    Copy all .mp4 files from subdirectories to target directory.
    
    Args:
        source_root: Root directory containing video subdirectories
        target_videos_dir: Target directory to copy all videos to
    """
    os.makedirs(target_videos_dir, exist_ok=True)
    
    copied_count = 0
    skipped_count = 0
    
    print(f"📁 Copying videos from {source_root} to {target_videos_dir}")
    
    for subdir in os.listdir(source_root):
        subdir_path = os.path.join(source_root, subdir)
        
        # Skip the target videos directory to avoid SameFileError
        if subdir == os.path.basename(target_videos_dir):
            print(f"  ⏭️  Skipping target directory: {subdir}")
            continue
            
        if os.path.isdir(subdir_path):
            print(f"  📂 Processing: {subdir}")
            
            for file in os.listdir(subdir_path):
                if file.endswith('.mp4'):
                    src_file = os.path.join(subdir_path, file)
                    dst_file = os.path.join(target_videos_dir, file)
                    
                    # Check if file already exists
                    if os.path.exists(dst_file):
                        print(f"    ⚠️  File already exists, skipping: {file}")
                        skipped_count += 1
                        continue
                    
                    try:
                        shutil.copy2(src_file, dst_file)
                        copied_count += 1
                        if copied_count % 100 == 0:
                            print(f"    ✅ Copied {copied_count} videos...")
                    except Exception as e:
                        print(f"    ❌ Error copying {file}: {e}")
                        skipped_count += 1
    
    print(f"\n✅ Video copying completed:")
    print(f"  Copied: {copied_count} files")
    print(f"  Skipped: {skipped_count} files")
    print(f"  Target: {target_videos_dir}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python copy_data_to_videos_dir.py <source_root> <target_videos_dir>")
        print("Example: python copy_data_to_videos_dir.py dataset/dataset dataset/videos")
        sys.exit(1)
    
    source_root = sys.argv[1]
    target_videos_dir = sys.argv[2]
    
    if not os.path.exists(source_root):
        print(f"❌ Source directory not found: {source_root}")
        sys.exit(1)
    
    copy_videos_to_folder(source_root, target_videos_dir)