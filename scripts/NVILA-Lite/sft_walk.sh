#!/bin/bash
#
# NVILA-Lite Supervised Fine-tuning Script for Walk Dataset
# Optimized for blind assistance navigation
#

# Use environment variables if set, otherwise use defaults
DEFAULT_RUN_NAME=${DEFAULT_RUN_NAME:-"NVILA-2B-Walk-Finetune"}
DEFAULT_GLOBAL_TRAIN_BATCH_SIZE=${DEFAULT_GLOBAL_TRAIN_BATCH_SIZE:-64}
DEFAULT_GRADIENT_ACCUMULATION_STEPS=${DEFAULT_GRADIENT_ACCUMULATION_STEPS:-8}

# Command line arguments
STAGE_PATH=${1:-"Efficient-Large-Model/NVILA-Lite-2B"}
DATA_MIXTURE=${2:-"walk-dataset"}
OUTPUT_DIR=${3:-"runs/train/nvila-2b-walk-finetune"}

echo "🔧 Loading training setup..."
source scripts/setups/train.sh

# Override GPU count if DEFAULT_GPUS_PER_NODE is set
if [ ! -z "$DEFAULT_GPUS_PER_NODE" ]; then
    GPUS_PER_NODE=$DEFAULT_GPUS_PER_NODE
    echo "Overriding GPUS_PER_NODE = $GPUS_PER_NODE"
    
    # Recalculate batch size with new GPU count
    PER_DEVICE_TRAIN_BATCH_SIZE=$((GLOBAL_TRAIN_BATCH_SIZE / NNODES / GPUS_PER_NODE / GRADIENT_ACCUMULATION_STEPS))
    echo "Recalculated PER_DEVICE_TRAIN_BATCH_SIZE = $PER_DEVICE_TRAIN_BATCH_SIZE"
fi

echo ""
echo "🎯 Training Configuration:"
echo "  Model: $STAGE_PATH"
echo "  Dataset: $DATA_MIXTURE"
echo "  Output: $OUTPUT_DIR"
echo "  Batch size per device: $PER_DEVICE_TRAIN_BATCH_SIZE"
echo "  Gradient accumulation: $GRADIENT_ACCUMULATION_STEPS"
echo ""

# Optional: Resume from checkpoint
RESUME_ARG=""
if [ ! -z "$RESUME_CHECKPOINT" ] && [ -d "$RESUME_CHECKPOINT" ]; then
    RESUME_ARG="--resume_from_checkpoint $RESUME_CHECKPOINT"
    echo "📂 Resuming from checkpoint: $RESUME_CHECKPOINT"
fi

# Optional: Evaluation configuration
EVAL_ARGS=""
if [ ! -z "$EVAL_DATA_MIXTURE" ]; then
    EVAL_ARGS="--eval_data_mixture $EVAL_DATA_MIXTURE"
    EVAL_ARGS="$EVAL_ARGS --evaluation_strategy ${EVALUATION_STRATEGY:-steps}"
    EVAL_ARGS="$EVAL_ARGS --eval_steps ${EVAL_STEPS:-100}"
    EVAL_ARGS="$EVAL_ARGS --per_device_eval_batch_size $PER_DEVICE_TRAIN_BATCH_SIZE"
    echo "📊 Evaluation enabled: $EVAL_DATA_MIXTURE every ${EVAL_STEPS:-100} steps"
fi

echo ""
echo "🚀 Starting training..."
echo ""

# Launch distributed training
torchrun \
    --nnodes=$NNODES \
    --nproc_per_node=$GPUS_PER_NODE \
    --node_rank=$NODE_RANK \
    --master_addr=$MASTER_ADDR \
    --master_port=$MASTER_PORT \
    llava/train/train_mem.py \
        --deepspeed scripts/zero3.json \
        --model_name_or_path $STAGE_PATH \
        --data_mixture $DATA_MIXTURE \
        $EVAL_ARGS \
        --vision_tower Efficient-Large-Model/paligemma-siglip-so400m-patch14-448 \
        --mm_vision_select_feature cls_patch \
        --mm_projector mlp_downsample_3x3_fix \
        --tune_vision_tower False \
        --tune_mm_projector True \
        --tune_language_model True \
        --mm_vision_select_layer -2 \
        --mm_use_im_start_end False \
        --mm_use_im_patch_token False \
        --image_aspect_ratio dynamic \
        --bf16 True \
        --output_dir $OUTPUT_DIR/model \
        --num_train_epochs 3 \
        --per_device_train_batch_size $PER_DEVICE_TRAIN_BATCH_SIZE \
        --gradient_accumulation_steps $GRADIENT_ACCUMULATION_STEPS \
        --save_strategy steps \
        --save_steps 100 \
        --save_total_limit 3 \
        --learning_rate 2e-4 \
        --weight_decay 0.0 \
        --warmup_ratio 0.03 \
        --lr_scheduler_type cosine \
        --logging_steps 1 \
        --model_max_length 2048 \
        --gradient_checkpointing True \
        --dataloader_num_workers 4 \
        --num_video_frames 4 \
        --fps 1.0 \
        --downsample_video True \
        --vflan_no_system_prompt True \
        --group_by_modality_length True \
        --lora_enable True \
        --lora_llm True \
        --lora_r 64 \
        --lora_alpha 128 \
        --lora_dropout 0.05 \
        --lora_bias none \
        --report_to wandb \
        $RESUME_ARG

TRAINING_EXIT_CODE=$?

if [ $TRAINING_EXIT_CODE -eq 0 ]; then
    echo ""
    echo "✅ Training completed successfully!"
else
    echo ""
    echo "❌ Training failed with exit code $TRAINING_EXIT_CODE"
fi

exit $TRAINING_EXIT_CODE