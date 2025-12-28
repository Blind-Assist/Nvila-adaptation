# #!/bin/bash

# SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# WALK_DIR="$SCRIPT_DIR/data_prepare/walk"

# # Variables for all script arguments
# DATASET_ROOT_DIR="llava/data/registry/datasets"
# DATASET_DIR="$DATASET_ROOT_DIR/dataset"
# FILTERED_JSON="$DATASET_ROOT_DIR/ground_truth.json"
# CONVERTED_JSON="$DATASET_DIR/converted.json"
# VIDEOS_DIR="$DATASET_DIR/videos"
# TRAIN_JSON="$DATASET_DIR/train.json"
# VAL_JSON="$DATASET_DIR/val.json"
# TEST_JSON="$DATASET_DIR/test.json"

# mkdir -p "$DATASET_DIR"
# mkdir -p "$VIDEOS_DIR"

# echo "=========================================="
# echo "Walk Dataset Preparation Pipeline"
# echo "=========================================="
# echo ""

# # 1. Load dataset
# echo "Step 1: Loading dataset from HuggingFace..."
# python "$WALK_DIR/load_dataset.py" "$DATASET_ROOT_DIR"

# # 2. Filter ground truth
# echo ""
# echo "Step 2: Filtering ground truth..."
# python "$WALK_DIR/filter_ground_truth.py" "$DATASET_ROOT_DIR"

# # 3. Convert to chat template
# echo ""
# echo "Step 3: Converting to chat template..."
# python "$WALK_DIR/convert_to_chat_template.py" "$FILTERED_JSON" "$CONVERTED_JSON"

# # 4. Copy data to videos directory
# echo ""
# echo "Step 4: Organizing video files..."
# python "$WALK_DIR/copy_data_to_videos_dir.py" "$DATASET_ROOT_DIR" "$VIDEOS_DIR"

# # 5. Split dataset
# echo ""
# echo "Step 5: Splitting dataset into train/val/test..."
# python "$WALK_DIR/split_dataset.py" "$CONVERTED_JSON" "$TRAIN_JSON" "$VAL_JSON" "$TEST_JSON"

# echo ""
# echo "=========================================="
# echo "All dataset preparation steps completed."
# echo "=========================================="
# echo ""
# echo "Dataset location: $DATASET_DIR"
# echo "  - Videos: $VIDEOS_DIR"
# echo "  - Train: $TRAIN_JSON"
# echo "  - Val: $VAL_JSON"
# echo "  - Test: $TEST_JSON"
# echo ""



















#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WALK_DIR="$SCRIPT_DIR/data_prepare/walk"

# Dataset size parameter (default: 50)
DATASET_SIZE=${1:-50}

# Variables for all script arguments
DATASET_ROOT_DIR="llava/data/registry/datasets"
DATASET_DIR="$DATASET_ROOT_DIR/dataset"
# Note: load_dataset.py now creates ground_truth directly as fine_grained_labels.json
GROUND_TRUTH_JSON="$DATASET_ROOT_DIR/fine_grained_labels.json"
CONVERTED_JSON="$DATASET_DIR/converted.json"
VIDEOS_DIR="$DATASET_DIR/videos"
TRAIN_JSON="$DATASET_DIR/train.json"
VAL_JSON="$DATASET_DIR/val.json"
TEST_JSON="$DATASET_DIR/test.json"

mkdir -p "$DATASET_DIR"
mkdir -p "$VIDEOS_DIR"

echo "=========================================="
echo "Walk Dataset Preparation Pipeline"
echo "=========================================="
echo "Dataset Size: $DATASET_SIZE samples"
echo ""

# 1. Load dataset (with size limit) - this creates ground truth for downloaded videos only
echo "Step 1: Loading dataset from HuggingFace..."
python "$WALK_DIR/load_dataset.py" "$DATASET_ROOT_DIR" "$DATASET_SIZE"

# 2. Skip filter step - load_dataset.py already creates filtered ground truth

# 3. Convert to chat template (alter only)
echo ""
echo "Step 2: Converting to chat template (alter field only)..."
python "$WALK_DIR/convert_to_chat_template.py" "$GROUND_TRUTH_JSON" "$CONVERTED_JSON"

# 4. Copy data to videos directory
echo ""
echo "Step 3: Organizing video files..."
python "$WALK_DIR/copy_data_to_videos_dir.py" "$DATASET_ROOT_DIR" "$VIDEOS_DIR"

# 5. Split dataset
echo ""
echo "Step 4: Splitting dataset into train/val/test..."
python "$WALK_DIR/split_dataset.py" "$CONVERTED_JSON" "$TRAIN_JSON" "$VAL_JSON" "$TEST_JSON"

echo ""
echo "=========================================="
echo "All dataset preparation steps completed."
echo "=========================================="
echo ""
echo "Dataset location: $DATASET_DIR"
echo "  - Videos: $VIDEOS_DIR"
echo "  - Train: $TRAIN_JSON"
echo "  - Val: $VAL_JSON"
echo "  - Test: $TEST_JSON"
echo "  - Total samples: $DATASET_SIZE"
echo ""
echo "Usage examples:"
echo "  ./4_walk_dataset_preparation.sh 50    # Start with 50 samples"
echo "  ./4_walk_dataset_preparation.sh 100   # Increase to 100 samples"
echo "  ./4_walk_dataset_preparation.sh 500   # Increase to 500 samples"
echo ""