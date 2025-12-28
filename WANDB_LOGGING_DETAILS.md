# What Gets Saved to WandB During Training

Complete breakdown of all metrics, logs, and data saved to your WandB dashboard.

## 🎯 Quick Overview

**WandB Saves:**
1. ✅ Training & validation metrics (loss, accuracy)
2. ✅ System metrics (GPU, CPU, memory)
3. ✅ Hyperparameters & configuration
4. ✅ Training logs & console output
5. ✅ Model checkpoints (optional)
6. ✅ Code version & git info
7. ❌ **NOT the full model files** (too large)
8. ❌ **NOT the dataset** (too large)

---

## 📈 1. Training Metrics (Real-Time)

### **Every Training Step:**

```
train/loss                    # Training loss (logged every step)
train/learning_rate           # Current learning rate
train/epoch                   # Current epoch (0, 1, 2, 3)
train/global_step             # Total steps (0, 1, 2, ... 282)
train/grad_norm              # Gradient norm (for monitoring stability)
```

**Example Values:**
```
Step 1:   train/loss = 2.85
Step 50:  train/loss = 1.92
Step 100: train/loss = 1.45
Step 282: train/loss = 0.68
```

### **Every Evaluation Step (every 100 steps):**

```
eval/loss                     # Validation loss
eval/accuracy                 # Validation accuracy (if computed)
eval/runtime                  # Time taken for evaluation
eval/samples_per_second       # Evaluation speed
```

---

## 💻 2. System Metrics (Real-Time)

### **GPU Metrics:**
```
system/gpu.0.gpu              # GPU utilization (0-100%)
system/gpu.0.memory           # GPU memory used (GB)
system/gpu.0.memoryAllocated  # GPU memory allocated (%)
system/gpu.0.temp             # GPU temperature (°C)
system/gpu.0.powerWatts       # GPU power consumption (W)
system/gpu.0.powerPercent     # GPU power usage (%)
```

### **CPU & Memory:**
```
system/cpu                    # CPU usage (%)
system/memory                 # RAM usage (%)
system/disk                   # Disk usage (%)
system/proc.memory.availableMB  # Available RAM (MB)
system/proc.memory.rssMB      # Process memory (MB)
```

### **Training Speed:**
```
train/samples_per_second      # Training throughput
train/steps_per_second        # Steps per second
train/tokens_per_second       # Tokens processed per second
```

---

## ⚙️ 3. Hyperparameters & Configuration

### **Model Configuration:**
```yaml
model_name_or_path: "Efficient-Large-Model/NVILA-Lite-2B"
vision_tower: "Efficient-Large-Model/paligemma-siglip-so400m-patch14-448"
mm_projector_type: "mlp_downsample_3x3_fix"
num_video_frames: 4
fps: 1.0
```

### **Training Configuration:**
```yaml
num_train_epochs: 3
per_device_train_batch_size: 8
gradient_accumulation_steps: 8
learning_rate: 0.0002
weight_decay: 0.0
warmup_ratio: 0.03
lr_scheduler_type: "cosine"
```

### **LoRA Configuration:**
```yaml
lora_enable: true
lora_r: 64
lora_alpha: 128
lora_dropout: 0.05
lora_bias: "none"
```

### **Dataset Configuration:**
```yaml
data_mixture: "walk-dataset"
train_samples: 6007
val_samples: 1287
image_aspect_ratio: "dynamic"
model_max_length: 2048
```

---

## 📝 4. Training Logs

### **Console Output:**
All printed output is captured:
```
Epoch 1/3
Step 1/282: loss=2.85, lr=0.0001
Step 2/282: loss=2.78, lr=0.0001
...
Step 100/282: loss=1.45, lr=0.0002
Evaluation: eval_loss=1.52
...
Training completed!
```

### **Warnings & Errors:**
```
[WARNING] Gradient overflow detected
[ERROR] CUDA out of memory
[INFO] Checkpoint saved at step 100
```

---

## 🔄 5. Training Progress

### **Epoch Progress:**
```
epoch: 0.33  # 1/3 of epoch 1
epoch: 1.0   # Completed epoch 1
epoch: 2.0   # Completed epoch 2
epoch: 3.0   # Completed epoch 3
```

### **Time Tracking:**
```
_timestamp: 1703765432.123  # Unix timestamp
_runtime: 3600.5            # Total runtime (seconds)
_step: 100                  # Current step
```

---

## 💾 6. Checkpoints (Optional)

### **What's Saved:**

By default, WandB saves:
- ✅ Checkpoint metadata (step, loss, metrics)
- ✅ Link to local checkpoint path
- ❌ **NOT the actual model files** (too large: 2-5 GB)

### **If You Enable Artifact Saving:**

You can optionally save model checkpoints as WandB artifacts:

```python
# This would need to be added to training code
wandb.save("checkpoint-100/*")  # Saves checkpoint files
```

**But typically:**
- Model files stay on your local disk
- Only metrics/configs go to WandB
- Upload full model to HuggingFace instead

---

## 📊 7. Visualizations (Auto-Generated)

WandB automatically creates:

### **Loss Curves:**
- Training loss over time
- Validation loss over time
- Loss comparison (train vs val)

### **Learning Rate Schedule:**
- LR warmup phase
- LR decay (cosine schedule)

### **System Resource Usage:**
- GPU utilization over time
- GPU memory over time
- CPU & RAM usage

### **Training Speed:**
- Samples per second
- Steps per second

---

## 🔍 8. Metadata

### **Run Information:**
```yaml
run_id: "xyz123abc"
run_name: "finetune-nvila-2b-walk"
run_url: "https://wandb.ai/vlm-blind-assist/NVILA-Walk/runs/xyz123"
tags: ["nvila", "walk", "blind-assist"]
notes: "NVILA Lite 2B finetuning on walk dataset"
```

### **Environment:**
```yaml
python_version: "3.10.12"
cuda_version: "12.1"
pytorch_version: "2.1.0"
transformers_version: "4.36.0"
os: "Linux"
hostname: "gpu-server-01"
```

### **Git Information (if available):**
```yaml
git_commit: "a1b2c3d4"
git_remote: "https://github.com/your-org/vila-adaptation"
```

---

## 📦 What's NOT Saved

### **❌ Large Files:**
- Full model weights (2-5 GB) - too large
- Training dataset (18 GB) - too large
- Video files (17 GB) - too large
- Complete checkpoints (unless explicitly saved)

### **✅ Where They Go:**
- **Model weights**: Local disk → Upload to HuggingFace
- **Dataset**: Local disk (prepared by scripts)
- **Checkpoints**: `runs/train/nvila-2b-walk-finetune/model/`

---

## 🎯 Practical Example

### **During Training, Your WandB Shows:**

**Summary Tab:**
```
Status: Running ✅
Runtime: 2h 34m
Steps: 150/282 (53%)
Loss: 1.23 (↓ from 2.85)
GPU Memory: 32.4 GB / 40 GB
```

**Charts Tab:**
```
[Training Loss Graph]
  ╱────────╲
 ╱          ╲___
╱               ────

[GPU Memory Graph]
████████████████░░░░  80%

[Learning Rate Graph]
   ╱╲
  ╱  ╲___
 ╱       ────────
```

**Logs Tab:**
```
14:23:05 | Step 100/282 | loss=1.45 | lr=2e-4
14:23:10 | Evaluation: eval_loss=1.52
14:23:15 | Checkpoint saved
14:23:20 | Step 101/282 | loss=1.44 | lr=2e-4
```

**System Tab:**
```
GPU 0: NVIDIA A100 40GB
  Utilization: 95%
  Memory: 32.4 GB / 40 GB
  Temperature: 72°C
  Power: 285W / 400W

CPU: 45%
RAM: 28.3 GB / 64 GB
```

---

## 📊 Complete Metrics List

### **Training Metrics:**
```
train/loss
train/learning_rate
train/epoch
train/global_step
train/grad_norm
train/samples_per_second
train/steps_per_second
```

### **Evaluation Metrics:**
```
eval/loss
eval/accuracy
eval/runtime
eval/samples_per_second
eval/steps_per_second
```

### **System Metrics:**
```
system/cpu
system/memory
system/disk
system/gpu.0.gpu
system/gpu.0.memory
system/gpu.0.memoryAllocated
system/gpu.0.temp
system/gpu.0.powerWatts
system/proc.memory.rssMB
system/proc.memory.availableMB
```

### **Custom Metrics (if you add them):**
```
custom/hazard_detection_acc
custom/navigation_acc
custom/weather_detection_acc
```

---

## 🔄 How Data is Logged

### **Real-Time Logging:**
```python
# Every training step (1-3 seconds)
wandb.log({
    "train/loss": 1.45,
    "train/lr": 0.0002,
    "step": 100
})

# Every 100 steps (evaluation)
wandb.log({
    "eval/loss": 1.52,
    "eval/accuracy": 0.78
})

# System metrics (every few seconds)
wandb.log({
    "system/gpu.0.memory": 32.4,
    "system/gpu.0.gpu": 95
})
```

### **Batch Updates:**
- Metrics are batched and sent every few seconds
- Reduces network overhead
- Ensures real-time visualization

---

## 💡 What You Can Do With WandB Data

### **During Training:**
1. ✅ Monitor loss in real-time
2. ✅ Check if model is learning
3. ✅ Watch for overfitting (train vs val loss)
4. ✅ Monitor GPU usage
5. ✅ Catch OOM errors early

### **After Training:**
1. ✅ Compare different runs
2. ✅ Analyze hyperparameter effects
3. ✅ Generate training reports
4. ✅ Share results with team
5. ✅ Download metrics as CSV
6. ✅ Create custom visualizations

### **Never Need To:**
1. ❌ Download full model from WandB (too large)
2. ❌ Store dataset in WandB (too large)
3. ❌ Backup checkpoints to WandB (use local disk)

---

## 🎯 Summary: What's in WandB

| Category | What's Saved | Size |
|----------|-------------|------|
| **Metrics** | Loss, accuracy, LR | < 1 MB |
| **System** | GPU, CPU, RAM usage | < 1 MB |
| **Logs** | Console output | < 10 MB |
| **Config** | All hyperparameters | < 1 MB |
| **Metadata** | Run info, environment | < 1 MB |
| **Plots** | Auto-generated charts | < 1 MB |
| **Model Files** | ❌ NOT saved (too large) | 0 MB |
| **Dataset** | ❌ NOT saved (too large) | 0 MB |
| **Total** | Lightweight tracking | ~15 MB |

**Model & Dataset Stay On:**
- 💾 Your local disk
- ☁️ HuggingFace (for model sharing)

---

## 📱 Access Your Data

### **Web Dashboard:**
```
https://wandb.ai/vlm-blind-assist/NVILA-Walk
```

### **API Access:**
```python
import wandb

api = wandb.Api()
run = api.run("vlm-blind-assist/NVILA-Walk/xyz123")

# Get metrics
metrics = run.history()
print(metrics['train/loss'])

# Get config
config = run.config
print(config['learning_rate'])
```

### **Export Data:**
```python
# Export to pandas DataFrame
df = run.history()
df.to_csv('training_metrics.csv')

# Export config
import json
with open('config.json', 'w') as f:
    json.dump(dict(run.config), f)
```

---

## ✅ Key Takeaways

1. **WandB saves**: Metrics, logs, configs, system stats
2. **WandB does NOT save**: Model files, dataset (too large)
3. **Size**: ~15 MB per training run (very lightweight)
4. **Purpose**: Track experiments, not store large files
5. **Model sharing**: Use HuggingFace, not WandB
6. **Real-time**: View training progress live
7. **Team access**: Everyone on vlm-blind-assist can view

🚀 **Perfect for experiment tracking, not file storage!**