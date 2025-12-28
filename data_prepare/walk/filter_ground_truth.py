"""
Ground truth filter for downloaded videos.

Filters fine_grained_labels.json to include only
ground truths of videos actually downloaded
by load_dataset.py.
"""

import json
from pathlib import Path
import sys

# Paths
BASE_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dataset")
GROUND_TRUTH_FILE = BASE_DIR / "fine_grained_labels.json"
MANIFEST_FILE = BASE_DIR / "manifest.json"
OUTPUT_FILE = BASE_DIR / "ground_truth.json"

def main():
    """Filter ground truth labels to match downloaded videos."""
    if not GROUND_TRUTH_FILE.exists() or not MANIFEST_FILE.exists():
        print("⚠️ Required files missing. Please run load_dataset.py first.")
        return

    # Load manifest (downloaded files)
    with open(MANIFEST_FILE, "r") as f:
        manifest = json.load(f)
    downloaded_filenames = {Path(p).name for p in manifest.keys()}

    # Load fine_grained_labels.json (complete)
    with open(GROUND_TRUTH_FILE, "r") as f:
        gt_data = json.load(f)

    # Filter ground truths
    print(f"🧠 Filtering {len(gt_data)} ground truth entries...")
    filtered = [
        item
        for item in gt_data
        if "video_path" in item and Path(item["video_path"]).name in downloaded_filenames
    ]

    # Save filtered file
    with open(OUTPUT_FILE, "w") as f:
        json.dump(filtered, f, indent=2)

    print(f"✅ Filtered ground truths: {len(filtered)} entries")
    print(f"📝 Saved to: {OUTPUT_FILE}")
    
    # Print statistics
    if filtered:
        print(f"\n📊 Ground Truth Statistics:")
        
        # Count by danger level
        danger_counts = {}
        for item in filtered:
            danger = item.get('danger_level', 'Unknown')
            danger_counts[danger] = danger_counts.get(danger, 0) + 1
        
        print(f"  By danger level:")
        for danger, count in sorted(danger_counts.items()):
            print(f"    {danger}: {count}")
        
        # Count by weather
        weather_counts = {}
        for item in filtered:
            weather = item.get('weather_condition', 'Unknown')
            weather_counts[weather] = weather_counts.get(weather, 0) + 1
        
        print(f"\n  By weather condition:")
        for weather, count in sorted(weather_counts.items()):
            print(f"    {weather}: {count}")

if __name__ == "__main__":
    main()