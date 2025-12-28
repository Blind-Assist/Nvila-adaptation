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

# HuggingFace Upload Configuration
HUGGINGFACE_REPO="blind-assist/nvila-walk"  # ← CHANGE THIS IF NEEDED
AUTO_UPLOAD=true  # Set to false to disable automatic upload

# Run Configuration
export DEFAULT_RUN_NAME="NVILA-2B-Walk-Finetune"
export WANDB_ENTITY="vlm-blind-assist"  # ← YOUR WANDB TEAM
export WANDB_PROJECT="NVILA-Walk"
export WANDB_NAME="finetune-nvila-2b-walk"

# GPU Configuration (adjust based on your hardware)
export DEFAULT_GPUS_PER_NODE=1  # Number of GPUs to use

# Batch Size Configuration
# For 48GB GPU (A6000/A100):
export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=64
export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8

# For 24GB GPU (RTX 3090/4090):
# export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=32
# export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8

# For 16GB GPU (RTX 4080):
# export DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=16
# export DEFAULT_GRADIENT_ACCUMULATION_STEPS=8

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
OUTPUT_DIR="runs/train/nvila-2b-walk-finetune"

# Optional: Resume from checkpoint
# export RESUME_CHECKPOINT="runs/train/nvila-2b-walk-finetune/model/checkpoint-500"

# ============================================================================
# Pre-flight Checks
# ============================================================================

echo "🔍 Pre-flight checks..."

# Check if dataset exists
if [ ! -f "llava/data/registry/datasets/dataset/train.json" ]; then
    echo "❌ Error: Training dataset not found!"
    echo "Please run: ./4_dataset_preparation.sh"
    exit 1
fi

if [ ! -f "llava/data/registry/datasets/dataset/val.json" ]; then
    echo "❌ Error: Validation dataset not found!"
    echo "Please run: ./4_dataset_preparation.sh"
    exit 1
fi

# Check if videos directory exists
if [ ! -d "llava/data/registry/datasets/dataset/videos" ]; then
    echo "❌ Error: Videos directory not found!"
    echo "Please run: ./4_dataset_preparation.sh"
    exit 1
fi

# Count samples
TRAIN_SAMPLES=$(jq length llava/data/registry/datasets/dataset/train.json 2>/dev/null || echo "unknown")
VAL_SAMPLES=$(jq length llava/data/registry/datasets/dataset/val.json 2>/dev/null || echo "unknown")

echo "✅ Dataset found:"
echo "  Training samples: $TRAIN_SAMPLES"
echo "  Validation samples: $VAL_SAMPLES"
echo ""

# Check GPU availability
if ! command -v nvidia-smi &> /dev/null; then
    echo "❌ Error: nvidia-smi not found. CUDA not available?"
    exit 1
fi

GPU_COUNT=$(nvidia-smi --list-gpus | wc -l)
GPU_INFO=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -n1)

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
EFFECTIVE_BATCH=$((PER_DEVICE_BATCH * DEFAULT_GPUS_PER_NODE * DEFAULT_GRADIENT_ACCUMULATION_STEPS))

echo "📊 Training Configuration:"
echo "  Model: $MODEL_NAME"
echo "  Dataset: Walk (Blind Assistance Navigation)"
echo "  Output: $OUTPUT_DIR"
echo ""
echo "  Batch Size Configuration:"
echo "    Per-device batch size: $PER_DEVICE_BATCH"
echo "    Gradient accumulation steps: $DEFAULT_GRADIENT_ACCUMULATION_STEPS"
echo "    Number of GPUs: $DEFAULT_GPUS_PER_NODE"
echo "    Effective batch size: $EFFECTIVE_BATCH"
echo ""
echo "  Training will take approximately:"
STEPS_PER_EPOCH=$((TRAIN_SAMPLES / EFFECTIVE_BATCH))
TOTAL_STEPS=$((STEPS_PER_EPOCH * 3))
echo "    Steps per epoch: ~$STEPS_PER_EPOCH"
echo "    Total steps (3 epochs): ~$TOTAL_STEPS"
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

# Log file
LOG_FILE="logs/walk-finetune-$(date +%Y%m%d_%H%M%S).log"

# Run training
bash scripts/NVILA-Lite/sft.sh \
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
    echo "📁 Model saved to: $OUTPUT_DIR/model"
    echo "📊 Logs saved to: $LOG_FILE"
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
    echo "  1. Evaluate model: python scripts/evaluate_walk.py"
    echo "  2. Test inference: python scripts/test_walk_inference.py"
    echo "  3. View training curves: tensorboard --logdir $OUTPUT_DIR"
    
else
    echo "❌ Training failed with exit code $TRAINING_EXIT_CODE"
    echo "📊 Check logs: $LOG_FILE"
    exit $TRAINING_EXIT_CODE
fi

echo "=========================================="