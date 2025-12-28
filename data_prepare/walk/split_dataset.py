# """
# Split walk dataset into train/validation/test sets.

# Performs stratified splitting based on danger level to ensure
# balanced representation across all splits.
# """

# import json
# import random
# import sys
# from collections import defaultdict

# def stratified_split_by_danger(data, train_ratio=0.7, val_ratio=0.15, seed=42):
#     """
#     Perform stratified split based on danger_level.
    
#     Args:
#         data: List of dataset samples
#         train_ratio: Proportion for training set (default: 0.7)
#         val_ratio: Proportion for validation set (default: 0.15)
#         seed: Random seed for reproducibility
        
#     Returns:
#         Tuple of (train_data, val_data, test_data)
#     """
#     random.seed(seed)
    
#     # Group by danger level - extract from GPT response
#     stratified_groups = defaultdict(list)
    
#     for item in data:
#         # Try to extract danger level from the GPT response
#         gpt_value = item.get('conversations', [{}])[1].get('value', '')
        
#         # Simple extraction - look for "Danger Level: X"
#         danger_level = "Unknown"
#         if "Danger Level: High" in gpt_value:
#             danger_level = "High"
#         elif "Danger Level: Mid" in gpt_value:
#             danger_level = "Mid"
#         elif "Danger Level: Low" in gpt_value:
#             danger_level = "Low"
        
#         stratified_groups[danger_level].append(item)
    
#     print(f"📊 Stratifying by danger level:")
#     for level, items in sorted(stratified_groups.items()):
#         print(f"  {level}: {len(items)} samples ({len(items)/len(data)*100:.1f}%)")
    
#     train_data = []
#     val_data = []
#     test_data = []
    
#     # Split each group proportionally
#     for level, items in stratified_groups.items():
#         random.shuffle(items)
        
#         n_train = int(len(items) * train_ratio)
#         n_val = int(len(items) * (train_ratio + val_ratio))
        
#         train_data.extend(items[:n_train])
#         val_data.extend(items[n_train:n_val])
#         test_data.extend(items[n_val:])
    
#     # Shuffle final splits
#     random.shuffle(train_data)
#     random.shuffle(val_data)
#     random.shuffle(test_data)
    
#     return train_data, val_data, test_data

# def split_dataset(input_path, train_path, val_path, test_path, 
#                   train_ratio=0.7, val_ratio=0.15, stratify=True):
#     """
#     Split dataset into train/validation/test sets.
    
#     Args:
#         input_path: Path to converted dataset JSON
#         train_path: Output path for training set
#         val_path: Output path for validation set
#         test_path: Output path for test set
#         train_ratio: Proportion for training (default: 0.7)
#         val_ratio: Proportion for validation (default: 0.15)
#         stratify: Whether to use stratified split (default: True)
#     """
#     with open(input_path, 'r') as f:
#         data = json.load(f)

#     print(f"📂 Splitting {len(data)} samples...")
    
#     if stratify and len(data) > 100:
#         # Use stratified split for larger datasets
#         train_data, val_data, test_data = stratified_split_by_danger(
#             data, train_ratio, val_ratio
#         )
#     else:
#         # Simple random split for smaller datasets
#         random.seed(42)
#         random.shuffle(data)
        
#         train_idx = int(len(data) * train_ratio)
#         val_idx = int(len(data) * (train_ratio + val_ratio))
        
#         train_data = data[:train_idx]
#         val_data = data[train_idx:val_idx]
#         test_data = data[val_idx:]
    
#     # Save splits
#     with open(train_path, 'w') as f:
#         json.dump(train_data, f, indent=4)
#     with open(val_path, 'w') as f:
#         json.dump(val_data, f, indent=4)
#     with open(test_path, 'w') as f:
#         json.dump(test_data, f, indent=4)
    
#     # Print statistics
#     print(f"\n✅ Dataset split completed:")
#     print(f"  Total samples: {len(data)}")
#     print(f"  Train: {len(train_data)} ({len(train_data)/len(data)*100:.1f}%)")
#     print(f"  Validation: {len(val_data)} ({len(val_data)/len(data)*100:.1f}%)")
#     print(f"  Test: {len(test_data)} ({len(test_data)/len(data)*100:.1f}%)")
    
#     # Print danger level distribution for each split if stratified
#     if stratify and len(data) > 100:
#         print(f"\n📊 Danger level distribution per split:")
        
#         for split_name, split_data in [('Train', train_data), 
#                                        ('Val', val_data), 
#                                        ('Test', test_data)]:
#             danger_counts = defaultdict(int)
            
#             for item in split_data:
#                 gpt_value = item.get('conversations', [{}])[1].get('value', '')
                
#                 if "Danger Level: High" in gpt_value:
#                     danger_counts["High"] += 1
#                 elif "Danger Level: Mid" in gpt_value:
#                     danger_counts["Mid"] += 1
#                 elif "Danger Level: Low" in gpt_value:
#                     danger_counts["Low"] += 1
#                 else:
#                     danger_counts["Unknown"] += 1
            
#             print(f"\n  {split_name}:")
#             for danger, count in sorted(danger_counts.items()):
#                 pct = count / len(split_data) * 100
#                 print(f"    {danger}: {count} ({pct:.1f}%)")
    
#     print(f"\n📁 Files saved:")
#     print(f"  Train: {train_path}")
#     print(f"  Val: {val_path}")
#     print(f"  Test: {test_path}")

# def main():
#     """Main function to split the dataset."""
#     if len(sys.argv) != 5:
#         print("Usage: python split_dataset.py <input_json> <train_json> <val_json> <test_json>")
#         print("Example: python split_dataset.py converted.json train.json val.json test.json")
#         sys.exit(1)
    
#     split_dataset(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
#     print("\n🏁 Dataset splitting completed.")

# if __name__ == "__main__":
#     main()


















"""
Split walk dataset into train/validation/test sets.

Performs simple random splitting since the alter-only format
doesn't include danger level metadata.
"""

import json
import random
import sys
from pathlib import Path

def split_dataset(input_path, train_path, val_path, test_path, 
                  train_ratio=0.7, val_ratio=0.15, seed=42):
    """
    Split dataset into train/validation/test sets.
    
    Args:
        input_path: Path to converted dataset JSON
        train_path: Output path for training set
        val_path: Output path for validation set
        test_path: Output path for test set
        train_ratio: Proportion for training (default: 0.7)
        val_ratio: Proportion for validation (default: 0.15)
        seed: Random seed for reproducibility
    """
    with open(input_path, 'r') as f:
        data = json.load(f)

    total = len(data)
    print(f"📂 Splitting {total} samples...")
    print(f"  Ratios: Train={train_ratio:.0%}, Val={val_ratio:.0%}, Test={1-train_ratio-val_ratio:.0%}")
    
    # Handle empty dataset
    if total == 0:
        print("⚠️ Warning: Dataset is empty! Creating empty split files.")
        with open(train_path, 'w') as f:
            json.dump([], f, indent=4)
        with open(val_path, 'w') as f:
            json.dump([], f, indent=4)
        with open(test_path, 'w') as f:
            json.dump([], f, indent=4)
        print(f"\n✅ Empty dataset split completed.")
        print(f"  Please check dataset preparation - no samples were processed.")
        return 0, 0, 0
    
    # Shuffle with fixed seed for reproducibility
    random.seed(seed)
    shuffled_data = data.copy()
    random.shuffle(shuffled_data)
    
    # Calculate split indices
    train_end = int(total * train_ratio)
    val_end = int(total * (train_ratio + val_ratio))
    
    train_data = shuffled_data[:train_end]
    val_data = shuffled_data[train_end:val_end]
    test_data = shuffled_data[val_end:]
    
    # Ensure at least 1 sample in each split for small datasets
    if len(val_data) == 0 and len(train_data) > 1:
        val_data = [train_data.pop()]
    if len(test_data) == 0 and len(train_data) > 1:
        test_data = [train_data.pop()]
    
    # Save splits
    with open(train_path, 'w') as f:
        json.dump(train_data, f, indent=4)
    with open(val_path, 'w') as f:
        json.dump(val_data, f, indent=4)
    with open(test_path, 'w') as f:
        json.dump(test_data, f, indent=4)
    
    # Print statistics
    print(f"\n✅ Dataset split completed:")
    print(f"  Total samples: {total}")
    print(f"  Train: {len(train_data)} ({len(train_data)/total*100:.1f}%)")
    print(f"  Validation: {len(val_data)} ({len(val_data)/total*100:.1f}%)")
    print(f"  Test: {len(test_data)} ({len(test_data)/total*100:.1f}%)")
    
    # Show sample entries
    print(f"\n📋 Sample entries:")
    if train_data:
        sample = train_data[0]
        print(f"  Video: {sample.get('video', 'N/A')}")
        response = sample.get('conversations', [{}])
        if len(response) > 1:
            print(f"  Response: {response[1].get('value', 'N/A')[:100]}...")
    
    print(f"\n📁 Files saved:")
    print(f"  Train: {train_path}")
    print(f"  Val: {val_path}")
    print(f"  Test: {test_path}")
    
    return len(train_data), len(val_data), len(test_data)

def main():
    """Main function to split the dataset."""
    if len(sys.argv) != 5:
        print("Usage: python split_dataset.py <input_json> <train_json> <val_json> <test_json>")
        print("Example: python split_dataset.py converted.json train.json val.json test.json")
        sys.exit(1)
    
    split_dataset(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    print("\n🏁 Dataset splitting completed.")

if __name__ == "__main__":
    main()