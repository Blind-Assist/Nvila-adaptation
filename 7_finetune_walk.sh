# #!/bin/bash
# #
# # NVILA Lite 2B - Walk Dataset Finetuning
# # WITH AUTOMATIC UPLOAD TO BLIND-ASSIST
# #

# set -e

# echo "=========================================="
# echo "NVILA Walk Dataset Finetuning"
# echo "=========================================="
# echo ""

# # ============================================================================
# # Configuration
# # ============================================================================

# # HuggingFace Upload Configuration
# HUGGINGFACE_REPO="blind-assist/nvila-walk"  # ← CHANGE THIS IF NEEDED
# AUTO_UPLOAD=true  # Set to false to disable automatic upload

# # Run Configuration
# export DEFAULT_RUN_NAME="NVILA-2B-Walk-Finetune"
# export WANDB_ENTITY="vlm-blind-assist"  # ← YOUR WANDB TEAM
# export WANDB_PROJECT="NVILA-Walk"
# export WANDB_NAME="finetune-nvila-2b-walk"

# # GPU Configuration (adjust based on your hardware)
# export DEFAULT_GPUS_PER_NODE=1  # Number of GPUs to use

# # Batch Size Configuration
# # For 48GB GPU (A6000/A100):
# export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=64
# export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8

# # For 24GB GPU (RTX 3090/4090):
# # export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=32
# # export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8

# # For 16GB GPU (RTX 4080):
# # export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=16
# # export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8

# # Training Configuration
# export FP16=false  # Use BF16 instead for better stability
# export BF16=true

# # Validation Configuration
# export EVAL_DATA_MIXTURE="walk-dataset-val"
# export EVAL_STEPS=100  # Evaluate every 100 steps
# export EVALUATION_STRATEGY="steps"

# # Dataset Paths
# TRAIN_DATASET="walk-dataset"
# VAL_DATASET="walk-dataset-val"

# # Model Configuration
# MODEL_NAME="Efficient-Large-Model/NVILA-Lite-2B"
# OUTPUT_DIR="runs/train/nvila-2b-walk-finetune"

# # Optional: Resume from checkpoint
# # export RESUME_CHECKPOINT="runs/train/nvila-2b-walk-finetune/model/checkpoint-500"

# # ============================================================================
# # Pre-flight Checks
# # ============================================================================

# echo "🔍 Pre-flight checks..."

# # Check if dataset exists
# if [ ! -f "llava/data/registry/datasets/dataset/train.json" ]; then
#     echo "❌ Error: Training dataset not found!"
#     echo "Please run: ./4_dataset_preparation.sh"
#     exit 1
# fi

# if [ ! -f "llava/data/registry/datasets/dataset/val.json" ]; then
#     echo "❌ Error: Validation dataset not found!"
#     echo "Please run: ./4_dataset_preparation.sh"
#     exit 1
# fi

# # Check if videos directory exists
# if [ ! -d "llava/data/registry/datasets/dataset/videos" ]; then
#     echo "❌ Error: Videos directory not found!"
#     echo "Please run: ./4_dataset_preparation.sh"
#     exit 1
# fi

# # Count samples
# TRAIN_SAMPLES=$(jq length llava/data/registry/datasets/dataset/train.json 2>/dev/null || echo "unknown")
# VAL_SAMPLES=$(jq length llava/data/registry/datasets/dataset/val.json 2>/dev/null || echo "unknown")

# echo "✅ Dataset found:"
# echo "  Training samples: $TRAIN_SAMPLES"
# echo "  Validation samples: $VAL_SAMPLES"
# echo ""

# # Check GPU availability
# if ! command -v nvidia-smi &> /dev/null; then
#     echo "❌ Error: nvidia-smi not found. CUDA not available?"
#     exit 1
# fi

# GPU_COUNT=$(nvidia-smi --list-gpus | wc -l)
# GPU_INFO=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -n1)

# echo "✅ GPU Configuration:"
# echo "  Available GPUs: $GPU_COUNT"
# echo "  GPU: $GPU_INFO"
# echo "  Using GPUs: $DEFAULT_GPUS_PER_NODE"
# echo ""

# # Check HuggingFace login if auto-upload is enabled
# if [ "$AUTO_UPLOAD" = true ]; then
#     echo "🔐 Checking HuggingFace authentication..."
#     if huggingface-cli whoami &> /dev/null; then
#         HF_USERNAME=$(huggingface-cli whoami 2>/dev/null | head -n1)
#         echo "✅ Logged in to HuggingFace as: $HF_USERNAME"
#         echo "   Will upload to: https://huggingface.co/$HUGGINGFACE_REPO"
#     else
#         echo "⚠️  Not logged in to HuggingFace"
#         echo "   Auto-upload will be skipped"
#         echo "   Run: huggingface-cli login"
#         AUTO_UPLOAD=false
#     fi
#     echo ""
# fi

# # ============================================================================
# # Training Configuration Summary
# # ============================================================================

# # Calculate effective batch size
# PER_DEVICE_BATCH=$((DEFAULT_GLOBAL_TRAIN_BATCH_SIZE / DEFAULT_GPUS_PER_NODE / DEFAULT_GRADIENT_ACCUMULATION_STEPS))
# EFFECTIVE_BATCH=$((PER_DEVICE_BATCH * DEFAULT_GPUS_PER_NODE * DEFAULT_GRADIENT_ACCUMULATION_STEPS))

# echo "📊 Training Configuration:"
# echo "  Model: $MODEL_NAME"
# echo "  Dataset: Walk (Blind Assistance Navigation)"
# echo "  Output: $OUTPUT_DIR"
# echo ""
# echo "  Batch Size Configuration:"
# echo "    Per-device batch size: $PER_DEVICE_BATCH"
# echo "    Gradient accumulation steps: $DEFAULT_GRADIENT_ACCUMULATION_STEPS"
# echo "    Number of GPUs: $DEFAULT_GPUS_PER_NODE"
# echo "    Effective batch size: $EFFECTIVE_BATCH"
# echo ""
# echo "  Training will take approximately:"
# STEPS_PER_EPOCH=$((TRAIN_SAMPLES / EFFECTIVE_BATCH))
# TOTAL_STEPS=$((STEPS_PER_EPOCH * 3))
# echo "    Steps per epoch: ~$STEPS_PER_EPOCH"
# echo "    Total steps (3 epochs): ~$TOTAL_STEPS"
# echo "    Evaluation every: $EVAL_STEPS steps"
# echo ""

# if [ "$AUTO_UPLOAD" = true ]; then
#     echo "  📤 Auto-upload: ENABLED"
#     echo "     Target: https://huggingface.co/$HUGGINGFACE_REPO"
# else
#     echo "  📤 Auto-upload: DISABLED"
# fi
# echo ""

# # ============================================================================
# # Start Training
# # ============================================================================

# read -p "Start training? (y/n) " -n 1 -r
# echo
# if [[ ! $REPLY =~ ^[Yy]$ ]]; then
#     echo "Training cancelled."
#     exit 0
# fi

# echo ""
# echo "🚀 Starting training..."
# echo ""

# # Create output directory
# mkdir -p "$OUTPUT_DIR"
# mkdir -p "logs"

# # Log file
# LOG_FILE="logs/walk-finetune-$(date +%Y%m%d_%H%M%S).log"

# # Run training
# bash scripts/NVILA-Lite/sft.sh \
#     $MODEL_NAME \
#     $TRAIN_DATASET \
#     $OUTPUT_DIR \
#     2>&1 | tee "$LOG_FILE"

# TRAINING_EXIT_CODE=${PIPESTATUS[0]}

# echo ""
# echo "=========================================="

# if [ $TRAINING_EXIT_CODE -eq 0 ]; then
#     echo "✅ Training completed successfully!"
#     echo ""
#     echo "📁 Model saved to: $OUTPUT_DIR/model"
#     echo "📊 Logs saved to: $LOG_FILE"
#     echo ""
    
#     # ========================================================================
#     # Automatic Upload to HuggingFace
#     # ========================================================================
    
#     if [ "$AUTO_UPLOAD" = true ]; then
#         echo "=========================================="
#         echo "📤 Uploading to HuggingFace"
#         echo "=========================================="
#         echo ""
#         echo "Repository: https://huggingface.co/$HUGGINGFACE_REPO"
#         echo "Source: $OUTPUT_DIR/model"
#         echo ""
        
#         # Check if repository exists, create if not
#         if ! huggingface-cli repo info "$HUGGINGFACE_REPO" --repo-type model &> /dev/null; then
#             echo "📝 Repository does not exist. Creating..."
            
#             # Extract organization and repo name
#             ORG_NAME=$(echo "$HUGGINGFACE_REPO" | cut -d'/' -f1)
#             REPO_NAME=$(echo "$HUGGINGFACE_REPO" | cut -d'/' -f2)
            
#             # Create repository
#             if huggingface-cli repo create "$REPO_NAME" --type model --organization "$ORG_NAME" 2>/dev/null; then
#                 echo "✅ Repository created"
#             else
#                 echo "⚠️  Could not create repository (may already exist or lack permissions)"
#             fi
#         fi
        
#         echo ""
#         echo "🚀 Starting upload..."
        
#         # Upload model
#         if huggingface-cli upload "$HUGGINGFACE_REPO" "$OUTPUT_DIR/model" --include="*"; then
#             echo ""
#             echo "=========================================="
#             echo "✅ Upload completed successfully!"
#             echo ""
#             echo "🎉 Your model is now available at:"
#             echo "   https://huggingface.co/$HUGGINGFACE_REPO"
#             echo ""
#             echo "📝 You can now:"
#             echo "   1. View model: https://huggingface.co/$HUGGINGFACE_REPO"
#             echo "   2. Edit model card on the website"
#             echo "   3. Share with others"
#             echo "   4. Load: load_pretrained_model('$HUGGINGFACE_REPO')"
#             echo "=========================================="
#         else
#             echo ""
#             echo "=========================================="
#             echo "❌ Upload failed!"
#             echo ""
#             echo "You can manually upload later with:"
#             echo "  huggingface-cli upload $HUGGINGFACE_REPO $OUTPUT_DIR/model --include=\"*\""
#             echo "=========================================="
#         fi
#     else
#         echo "ℹ️  Auto-upload is disabled"
#         echo ""
#         echo "To upload manually:"
#         echo "  huggingface-cli upload $HUGGINGFACE_REPO $OUTPUT_DIR/model --include=\"*\""
#     fi
    
#     echo ""
#     echo "Next steps:"
#     echo "  1. Evaluate model: python scripts/evaluate_walk.py"
#     echo "  2. Test inference: python scripts/test_walk_inference.py"
#     echo "  3. View training curves: tensorboard --logdir $OUTPUT_DIR"
    
# else
#     echo "❌ Training failed with exit code $TRAINING_EXIT_CODE"
#     echo "📊 Check logs: $LOG_FILE"
#     exit $TRAINING_EXIT_CODE
# fi

# echo "=========================================="

















#!/bin/bash
#
# NVILA Lite 2B - Walk Dataset Finetuning
# WITH AUTOMATIC UPLOAD TO BLIND-ASSIST
#

set -e

echo "=========================================="
echo "NVILA Walk Dataset Finetuning"
echo "=========================================="
echo ""

# ============================================================================
# Configuration
# ============================================================================

# Get dataset size from training data
TRAIN_JSON="llava/data/registry/datasets/dataset/train.json"
VAL_JSON_PATH="llava/data/registry/datasets/dataset/val.json"
TEST_JSON_PATH="llava/data/registry/datasets/dataset/test.json"

# Check files exist and get counts using Python (more reliable than jq)
get_json_length() {
    python3 -c "import json; print(len(json.load(open('$1'))))" 2>/dev/null || echo "0"
}

if [ -f "$TRAIN_JSON" ]; then
    TRAIN_SIZE=$(get_json_length "$TRAIN_JSON")
else
    TRAIN_SIZE="0"
fi

if [ -f "$VAL_JSON_PATH" ]; then
    VAL_SIZE=$(get_json_length "$VAL_JSON_PATH")
else
    VAL_SIZE="0"
fi

if [ -f "$TEST_JSON_PATH" ]; then
    TEST_SIZE=$(get_json_length "$TEST_JSON_PATH")
else
    TEST_SIZE="0"
fi

TOTAL_DATASET_SIZE=$((TRAIN_SIZE + VAL_SIZE + TEST_SIZE))

# Timestamp for unique run identification
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# ============================================================================
# Naming Convention - All names include dataset size
# ============================================================================

# Base name pattern: nvila-walk-{size}samples
BASE_NAME="nvila-walk-${TOTAL_DATASET_SIZE}samples"

# HuggingFace Upload Configuration - includes dataset size
HUGGINGFACE_REPO="blind-assist/${BASE_NAME}"
AUTO_UPLOAD=true  # Set to false to disable automatic upload

# Run Configuration - includes dataset size
export DEFAULT_RUN_NAME="NVILA-2B-Walk-${TOTAL_DATASET_SIZE}samples-${TIMESTAMP}"
export WANDB_ENTITY="vlm-blind-assist"  # ← YOUR WANDB TEAM
export WANDB_PROJECT="NVILA-Walk"
export WANDB_NAME="${BASE_NAME}-${TIMESTAMP}"

# Output directory - includes dataset size
OUTPUT_DIR="runs/train/${BASE_NAME}-${TIMESTAMP}"

# GPU Configuration (adjust based on your hardware)
export DEFAULT_GPUS_PER_NODE=1  # Number of GPUs to use

# ============================================================================
# Batch Size Configuration - REDUCED FOR MEMORY
# ============================================================================
# For A40 (46GB) with video training - use smaller batches
export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=8
export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8
# Effective batch size = 8 (good for small datasets)

# Alternative configurations:
# For 24GB GPU (RTX 3090/4090):
# export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=4
# export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8

# For 16GB GPU:
# export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=2
# export DEFAULT_GRADIENT_ACCUMULATION_STEPS=16

# Training Configuration
export FP16=false  # Use BF16 instead for better stability
export BF16=true

# Validation Configuration
export EVAL_DATA_MIXTURE="walk-dataset-val"
export EVAL_STEPS=100  # Evaluate every 100 steps
export EVALUATION_STRATEGY="steps"

# Dataset Paths
TRAIN_DATASET="walk-dataset"
VAL_DATASET="walk-dataset-val"

# Model Configuration
MODEL_NAME="Efficient-Large-Model/NVILA-Lite-2B"

# Optional: Resume from checkpoint
# export RESUME_CHECKPOINT="runs/train/nvila-2b-walk-finetune/model/checkpoint-500"

# ============================================================================
# Pre-flight Checks
# ============================================================================

echo "🔍 Pre-flight checks..."

# Check if dataset exists
if [ ! -f "$TRAIN_JSON" ]; then
    echo "❌ Error: Training dataset not found at $TRAIN_JSON"
    echo "Please run: ./4_walk_dataset_preparation.sh <size>"
    exit 1
fi

if [ "$TRAIN_SIZE" -eq 0 ]; then
    echo "❌ Error: Training dataset is empty!"
    echo "Please run: ./4_walk_dataset_preparation.sh <size>"
    exit 1
fi

if [ ! -f "$VAL_JSON_PATH" ]; then
    echo "❌ Error: Validation dataset not found!"
    echo "Please run: ./4_walk_dataset_preparation.sh <size>"
    exit 1
fi

# Check if videos directory exists and has files
VIDEOS_DIR="llava/data/registry/datasets/dataset/videos"
if [ ! -d "$VIDEOS_DIR" ]; then
    echo "❌ Error: Videos directory not found!"
    echo "Please run: ./4_walk_dataset_preparation.sh <size>"
    exit 1
fi

VIDEO_COUNT=$(ls "$VIDEOS_DIR"/*.mp4 2>/dev/null | wc -l)
if [ "$VIDEO_COUNT" -eq 0 ]; then
    echo "❌ Error: No video files found in $VIDEOS_DIR"
    echo "Please run: ./4_walk_dataset_preparation.sh <size>"
    exit 1
fi

echo "✅ Dataset found:"
echo "  Training samples: $TRAIN_SIZE"
echo "  Validation samples: $VAL_SIZE"
echo "  Test samples: $TEST_SIZE"
echo "  Total dataset size: $TOTAL_DATASET_SIZE"
echo "  Video files: $VIDEO_COUNT"
echo ""

# Check GPU availability
if ! command -v nvidia-smi &> /dev/null; then
    echo "❌ Error: nvidia-smi not found. CUDA not available?"
    exit 1
fi

GPU_COUNT=$(nvidia-smi --list-gpus | wc -l)
GPU_INFO=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -n1)
GPU_MEM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -n1)

echo "✅ GPU Configuration:"
echo "  Available GPUs: $GPU_COUNT"
echo "  GPU: $GPU_INFO"
echo "  Using GPUs: $DEFAULT_GPUS_PER_NODE"
echo ""

# Check HuggingFace login if auto-upload is enabled
if [ "$AUTO_UPLOAD" = true ]; then
    echo "🔐 Checking HuggingFace authentication..."
    if huggingface-cli whoami &> /dev/null; then
        HF_USERNAME=$(huggingface-cli whoami 2>/dev/null | head -n1)
        echo "✅ Logged in to HuggingFace as: $HF_USERNAME"
        echo "   Will upload to: https://huggingface.co/$HUGGINGFACE_REPO"
    else
        echo "⚠️  Not logged in to HuggingFace"
        echo "   Auto-upload will be skipped"
        echo "   Run: huggingface-cli login"
        AUTO_UPLOAD=false
    fi
    echo ""
fi

# ============================================================================
# Training Configuration Summary
# ============================================================================

# Calculate effective batch size
PER_DEVICE_BATCH=$((DEFAULT_GLOBAL_TRAIN_BATCH_SIZE / DEFAULT_GPUS_PER_NODE / DEFAULT_GRADIENT_ACCUMULATION_STEPS))
if [ "$PER_DEVICE_BATCH" -lt 1 ]; then
    PER_DEVICE_BATCH=1
fi
EFFECTIVE_BATCH=$((PER_DEVICE_BATCH * DEFAULT_GPUS_PER_NODE * DEFAULT_GRADIENT_ACCUMULATION_STEPS))

echo "📊 Training Configuration:"
echo "  ┌─────────────────────────────────────────────────────┐"
echo "  │ Run Name:     $DEFAULT_RUN_NAME"
echo "  │ Base Name:    $BASE_NAME"
echo "  │ Model:        $MODEL_NAME"
echo "  │ Dataset Size: $TOTAL_DATASET_SIZE samples"
echo "  │ Output Dir:   $OUTPUT_DIR"
echo "  │ HF Repo:      $HUGGINGFACE_REPO"
echo "  │ WandB Name:   $WANDB_NAME"
echo "  └─────────────────────────────────────────────────────┘"
echo ""
echo "  Batch Size Configuration (optimized for video training):"
echo "    Per-device batch size: $PER_DEVICE_BATCH"
echo "    Gradient accumulation steps: $DEFAULT_GRADIENT_ACCUMULATION_STEPS"
echo "    Number of GPUs: $DEFAULT_GPUS_PER_NODE"
echo "    Effective batch size: $EFFECTIVE_BATCH"
echo ""
echo "  Training will take approximately:"
if [ "$EFFECTIVE_BATCH" -gt 0 ]; then
    STEPS_PER_EPOCH=$((TRAIN_SIZE / EFFECTIVE_BATCH))
    if [ "$STEPS_PER_EPOCH" -eq 0 ]; then
        STEPS_PER_EPOCH=1
    fi
    TOTAL_STEPS=$((STEPS_PER_EPOCH * 3))
    echo "    Steps per epoch: ~$STEPS_PER_EPOCH"
    echo "    Total steps (3 epochs): ~$TOTAL_STEPS"
else
    echo "    Steps per epoch: calculating..."
fi
echo "    Evaluation every: $EVAL_STEPS steps"
echo ""

if [ "$AUTO_UPLOAD" = true ]; then
    echo "  📤 Auto-upload: ENABLED"
    echo "     Target: https://huggingface.co/$HUGGINGFACE_REPO"
else
    echo "  📤 Auto-upload: DISABLED"
fi
echo ""

# ============================================================================
# Start Training
# ============================================================================

read -p "Start training? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Training cancelled."
    exit 0
fi

echo ""
echo "🚀 Starting training..."
echo ""

# Create output directory
mkdir -p "$OUTPUT_DIR"
mkdir -p "logs"

# Save run configuration
CONFIG_FILE="$OUTPUT_DIR/run_config.json"
cat > "$CONFIG_FILE" << EOF
{
    "run_name": "$DEFAULT_RUN_NAME",
    "base_name": "$BASE_NAME",
    "timestamp": "$TIMESTAMP",
    "dataset_size": {
        "train": $TRAIN_SIZE,
        "val": $VAL_SIZE,
        "test": $TEST_SIZE,
        "total": $TOTAL_DATASET_SIZE
    },
    "model": "$MODEL_NAME",
    "output_dir": "$OUTPUT_DIR",
    "huggingface_repo": "$HUGGINGFACE_REPO",
    "wandb": {
        "entity": "$WANDB_ENTITY",
        "project": "$WANDB_PROJECT",
        "name": "$WANDB_NAME"
    },
    "batch_size": {
        "per_device": $PER_DEVICE_BATCH,
        "gradient_accumulation": $DEFAULT_GRADIENT_ACCUMULATION_STEPS,
        "effective": $EFFECTIVE_BATCH
    },
    "gpus": $DEFAULT_GPUS_PER_NODE
}
EOF
echo "📝 Run configuration saved to: $CONFIG_FILE"

# Log file - includes dataset size
LOG_FILE="logs/${BASE_NAME}-${TIMESTAMP}.log"

# Run training
bash scripts/NVILA-Lite/sft_walk.sh \
    $MODEL_NAME \
    $TRAIN_DATASET \
    $OUTPUT_DIR \
    2>&1 | tee "$LOG_FILE"

TRAINING_EXIT_CODE=${PIPESTATUS[0]}

echo ""
echo "=========================================="

if [ $TRAINING_EXIT_CODE -eq 0 ]; then
    echo "✅ Training completed successfully!"
    echo ""
    echo "📁 Summary:"
    echo "  ┌─────────────────────────────────────────────────────┐"
    echo "  │ Run Name:     $DEFAULT_RUN_NAME"
    echo "  │ Dataset Size: $TOTAL_DATASET_SIZE samples"
    echo "  │ Model Path:   $OUTPUT_DIR/model"
    echo "  │ Log File:     $LOG_FILE"
    echo "  └─────────────────────────────────────────────────────┘"
    echo ""
    
    # ========================================================================
    # Automatic Upload to HuggingFace
    # ========================================================================
    
    if [ "$AUTO_UPLOAD" = true ]; then
        echo "=========================================="
        echo "📤 Uploading to HuggingFace"
        echo "=========================================="
        echo ""
        echo "Repository: https://huggingface.co/$HUGGINGFACE_REPO"
        echo "Source: $OUTPUT_DIR/model"
        echo "Dataset Size: $TOTAL_DATASET_SIZE samples"
        echo ""
        
        # Check if repository exists, create if not
        if ! huggingface-cli repo info "$HUGGINGFACE_REPO" --repo-type model &> /dev/null; then
            echo "📝 Repository does not exist. Creating..."
            
            # Extract organization and repo name
            ORG_NAME=$(echo "$HUGGINGFACE_REPO" | cut -d'/' -f1)
            REPO_NAME=$(echo "$HUGGINGFACE_REPO" | cut -d'/' -f2)
            
            # Create repository
            if huggingface-cli repo create "$REPO_NAME" --type model --organization "$ORG_NAME" 2>/dev/null; then
                echo "✅ Repository created"
            else
                echo "⚠️  Could not create repository (may already exist or lack permissions)"
            fi
        fi
        
        # Create README.md for HuggingFace model card
        README_FILE="$OUTPUT_DIR/model/README.md"
        mkdir -p "$OUTPUT_DIR/model"
        cat > "$README_FILE" << EOF
---
license: apache-2.0
tags:
- vision
- video
- blind-assistance
- navigation
- nvila
base_model: Efficient-Large-Model/NVILA-Lite-2B
datasets:
- blind-assist/walk-train
---

# $BASE_NAME

Fine-tuned NVILA-Lite-2B model for blind assistance navigation.

## Model Details

- **Base Model:** Efficient-Large-Model/NVILA-Lite-2B
- **Training Dataset Size:** $TOTAL_DATASET_SIZE samples
  - Train: $TRAIN_SIZE
  - Validation: $VAL_SIZE
  - Test: $TEST_SIZE
- **Training Date:** $(date +%Y-%m-%d)
- **Run Name:** $DEFAULT_RUN_NAME

## Task

Given visual input from a user's forward perspective, generate exactly one short sentence to guide a visually impaired user by:
- Identifying critical obstacles or landmarks
- Describing locations using clock directions (12 o'clock is straight ahead)
- Including relevant details (size, material, distance)
- Giving one clear action
- Prioritizing immediate safety

## Example Output

\`\`\`
"At 1 o'clock direction there is a tree, be careful to avoid it."
\`\`\`

## Usage

\`\`\`python
from llava.model.builder import load_pretrained_model

model_path = "$HUGGINGFACE_REPO"
tokenizer, model, image_processor, context_len = load_pretrained_model(model_path)
\`\`\`

## Training Configuration

- Batch Size: $EFFECTIVE_BATCH (effective)
- GPUs: $DEFAULT_GPUS_PER_NODE
- Precision: BF16

EOF
        echo "📝 Created model card: $README_FILE"
        
        echo ""
        echo "🚀 Starting upload..."
        
        # Upload model
        if huggingface-cli upload "$HUGGINGFACE_REPO" "$OUTPUT_DIR/model" --include="*"; then
            echo ""
            echo "=========================================="
            echo "✅ Upload completed successfully!"
            echo ""
            echo "🎉 Your model is now available at:"
            echo "   https://huggingface.co/$HUGGINGFACE_REPO"
            echo ""
            echo "📝 Model Details:"
            echo "   Name: $BASE_NAME"
            echo "   Dataset Size: $TOTAL_DATASET_SIZE samples"
            echo "   Timestamp: $TIMESTAMP"
            echo ""
            echo "📝 You can now:"
            echo "   1. View model: https://huggingface.co/$HUGGINGFACE_REPO"
            echo "   2. Edit model card on the website"
            echo "   3. Share with others"
            echo "   4. Load: load_pretrained_model('$HUGGINGFACE_REPO')"
            echo "=========================================="
        else
            echo ""
            echo "=========================================="
            echo "❌ Upload failed!"
            echo ""
            echo "You can manually upload later with:"
            echo "  huggingface-cli upload $HUGGINGFACE_REPO $OUTPUT_DIR/model --include=\"*\""
            echo "=========================================="
        fi
    else
        echo "ℹ️  Auto-upload is disabled"
        echo ""
        echo "To upload manually:"
        echo "  huggingface-cli upload $HUGGINGFACE_REPO $OUTPUT_DIR/model --include=\"*\""
    fi
    
    echo ""
    echo "Next steps:"
    echo "  1. Evaluate model: python scripts/evaluate_walk.py --model $OUTPUT_DIR/model"
    echo "  2. Test inference: python scripts/test_walk_inference.py --model $OUTPUT_DIR/model"
    echo "  3. View training curves: tensorboard --logdir $OUTPUT_DIR"
    echo "  4. Increase dataset: ./4_walk_dataset_preparation.sh 100  # Then retrain"
    
else
    echo "❌ Training failed with exit code $TRAINING_EXIT_CODE"
    echo "📊 Check logs: $LOG_FILE"
    exit $TRAINING_EXIT_CODE
fi

echo "=========================================="