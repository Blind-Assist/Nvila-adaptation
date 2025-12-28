"""
Verification script for Walk dataset preparation.

This script checks that all dataset preparation steps completed successfully
and the data is ready for training.
"""

import json
import os
import sys
from pathlib import Path
from collections import Counter

def check_file_exists(path, description):
    """Check if a file exists and print status."""
    if Path(path).exists():
        size = os.path.getsize(path)
        size_mb = size / (1024 * 1024)
        print(f"  ✅ {description}: {path} ({size_mb:.2f} MB)")
        return True
    else:
        print(f"  ❌ {description} MISSING: {path}")
        return False

def check_directory(path, description, expected_files=None):
    """Check if a directory exists and optionally verify file count."""
    if Path(path).is_dir():
        files = list(Path(path).glob("*"))
        count = len(files)
        print(f"  ✅ {description}: {path} ({count} files)")
        
        if expected_files and count != expected_files:
            print(f"    ⚠️  Expected {expected_files} files, found {count}")
        
        return True, count
    else:
        print(f"  ❌ {description} MISSING: {path}")
        return False, 0

def analyze_json_data(path, name):
    """Analyze a JSON dataset file."""
    try:
        with open(path, 'r') as f:
            data = json.load(f)
        
        print(f"\n  📊 {name} Analysis:")
        print(f"    Total samples: {len(data)}")
        
        # Analyze danger levels
        danger_levels = []
        weather_conditions = []
        area_types = []
        
        for item in data:
            if 'conversations' in item:
                gpt_value = item['conversations'][1]['value']
                
                # Extract danger level
                if "Danger Level: High" in gpt_value:
                    danger_levels.append("High")
                elif "Danger Level: Mid" in gpt_value:
                    danger_levels.append("Mid")
                elif "Danger Level: Low" in gpt_value:
                    danger_levels.append("Low")
                
                # Extract weather
                if "Weather:" in gpt_value:
                    weather_line = [line for line in gpt_value.split('\n') if 'Weather:' in line]
                    if weather_line:
                        weather = weather_line[0].split('Weather:')[1].strip()
                        weather_conditions.append(weather)
                
                # Extract area type
                if "Area Type:" in gpt_value:
                    area_line = [line for line in gpt_value.split('\n') if 'Area Type:' in line]
                    if area_line:
                        area = area_line[0].split('Area Type:')[1].strip()
                        area_types.append(area)
        
        if danger_levels:
            print(f"\n    Danger Level Distribution:")
            danger_counter = Counter(danger_levels)
            for level, count in danger_counter.most_common():
                pct = (count / len(danger_levels)) * 100
                print(f"      {level}: {count} ({pct:.1f}%)")
        
        if weather_conditions:
            print(f"\n    Weather Distribution:")
            weather_counter = Counter(weather_conditions)
            for weather, count in weather_counter.most_common(5):
                pct = (count / len(weather_conditions)) * 100
                print(f"      {weather}: {count} ({pct:.1f}%)")
        
        if area_types:
            print(f"\n    Area Type Distribution:")
            area_counter = Counter(area_types)
            for area, count in area_counter.most_common(5):
                pct = (count / len(area_types)) * 100
                print(f"      {area}: {count} ({pct:.1f}%)")
        
        # Show sample
        if len(data) > 0:
            print(f"\n    📋 Sample Entry:")
            sample = data[0]
            if 'video' in sample:
                print(f"      Video: {sample['video']}")
            if 'conversations' in sample:
                human_msg = sample['conversations'][0]['value'][:100]
                gpt_msg = sample['conversations'][1]['value'][:200]
                print(f"      Human: {human_msg}...")
                print(f"      GPT: {gpt_msg}...")
        
        return True, len(data)
        
    except Exception as e:
        print(f"  ❌ Error analyzing {name}: {e}")
        return False, 0

def main():
    """Main verification function."""
    if len(sys.argv) > 1:
        base_dir = Path(sys.argv[1])
    else:
        base_dir = Path("llava/data/registry/datasets")
    
    dataset_dir = base_dir / "dataset"
    
    print("=" * 60)
    print("Walk Dataset Verification")
    print("=" * 60)
    print(f"\nBase directory: {base_dir}")
    print(f"Dataset directory: {dataset_dir}\n")
    
    all_checks_passed = True
    
    # Check Step 1: Load Dataset
    print("\n1️⃣  Checking Dataset Download...")
    check1 = check_file_exists(base_dir / "manifest.json", "Manifest")
    check2 = check_file_exists(base_dir / "fine_grained_labels.json", "Ground Truth")
    all_checks_passed = all_checks_passed and check1 and check2
    
    # Check Step 2: Filter Ground Truth
    print("\n2️⃣  Checking Ground Truth Filtering...")
    check3 = check_file_exists(base_dir / "ground_truth.json", "Filtered Ground Truth")
    all_checks_passed = all_checks_passed and check3
    
    # Check Step 3: Convert to Chat Template
    print("\n3️⃣  Checking Chat Template Conversion...")
    check4 = check_file_exists(dataset_dir / "converted.json", "Converted Dataset")
    all_checks_passed = all_checks_passed and check4
    
    # Check Step 4: Videos Directory
    print("\n4️⃣  Checking Video Organization...")
    check5, video_count = check_directory(dataset_dir / "videos", "Videos Directory")
    all_checks_passed = all_checks_passed and check5
    
    if video_count > 0:
        # Check for .mp4 files
        mp4_files = list((dataset_dir / "videos").glob("*.mp4"))
        print(f"    MP4 files: {len(mp4_files)}")
        
        if len(mp4_files) != video_count:
            print(f"    ⚠️  Found non-MP4 files in videos directory")
    
    # Check Step 5: Train/Val/Test Splits
    print("\n5️⃣  Checking Dataset Splits...")
    check6 = check_file_exists(dataset_dir / "train.json", "Training Set")
    check7 = check_file_exists(dataset_dir / "val.json", "Validation Set")
    check8 = check_file_exists(dataset_dir / "test.json", "Test Set")
    all_checks_passed = all_checks_passed and check6 and check7 and check8
    
    # Detailed analysis of splits
    if check6 and check7 and check8:
        print("\n" + "=" * 60)
        print("Dataset Split Analysis")
        print("=" * 60)
        
        train_ok, train_count = analyze_json_data(dataset_dir / "train.json", "Training Set")
        val_ok, val_count = analyze_json_data(dataset_dir / "val.json", "Validation Set")
        test_ok, test_count = analyze_json_data(dataset_dir / "test.json", "Test Set")
        
        total = train_count + val_count + test_count
        print(f"\n  📈 Overall Statistics:")
        print(f"    Total samples: {total}")
        print(f"    Train: {train_count} ({train_count/total*100:.1f}%)")
        print(f"    Val: {val_count} ({val_count/total*100:.1f}%)")
        print(f"    Test: {test_count} ({test_count/total*100:.1f}%)")
        
        # Check ratios
        if abs(train_count/total - 0.7) > 0.05:
            print(f"    ⚠️  Train ratio deviates from expected 70%")
        if abs(val_count/total - 0.15) > 0.03:
            print(f"    ⚠️  Val ratio deviates from expected 15%")
        if abs(test_count/total - 0.15) > 0.03:
            print(f"    ⚠️  Test ratio deviates from expected 15%")
    
    # Check disk usage
    print("\n" + "=" * 60)
    print("Storage Usage")
    print("=" * 60)
    
    def get_dir_size(path):
        """Calculate total size of directory."""
        total = 0
        try:
            for entry in Path(path).rglob('*'):
                if entry.is_file():
                    total += entry.stat().st_size
        except:
            pass
        return total
    
    if dataset_dir.exists():
        total_size = get_dir_size(dataset_dir)
        total_gb = total_size / (1024**3)
        print(f"  Total dataset size: {total_gb:.2f} GB")
        
        videos_size = get_dir_size(dataset_dir / "videos")
        videos_gb = videos_size / (1024**3)
        print(f"  Videos: {videos_gb:.2f} GB")
        
        json_size = total_size - videos_size
        json_mb = json_size / (1024**2)
        print(f"  JSON files: {json_mb:.2f} MB")
    
    # Final verdict
    print("\n" + "=" * 60)
    if all_checks_passed:
        print("✅ All checks passed! Dataset is ready for training.")
        print("\nNext steps:")
        print("  1. Review the statistics above")
        print("  2. Run training: ./6_finetune_blind_assist.sh")
        print("  3. Monitor: tensorboard --logdir ./checkpoints/")
    else:
        print("❌ Some checks failed. Please review the errors above.")
        print("\nTroubleshooting:")
        print("  1. Re-run: ./4_dataset_preparation.sh")
        print("  2. Check logs for specific error messages")
        print("  3. Verify HuggingFace credentials: huggingface-cli login")
    print("=" * 60)
    
    return 0 if all_checks_passed else 1

if __name__ == "__main__":
    sys.exit(main())