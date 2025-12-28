"""
Convert walk dataset to VILA chat template format.

Converts the ground truth data into the conversation format
expected by VILA for vision-language model training.
"""

import json
import sys

def convert_to_dataset_format(input_path, output_path):
    """
    Convert ground truth to VILA chat template format.
    
    Args:
        input_path: Path to ground_truth.json
        output_path: Path to save converted.json
    """
    with open(input_path, 'r') as f:
        data = json.load(f)

    output = []
    skipped = 0
    
    print(f"📝 Converting {len(data)} samples to chat template format...")
    
    for item in data:
        try:
            # Get video path
            video = item.get("video", item.get("video_path", ""))
            if video.startswith("./"):
                video = video[2:]
            
            # Get labels - combine summary and alert
            summary = item.get("summary", "")
            alert = item.get("alert", "")
            
            # Build comprehensive response
            gpt_value = summary
            if alert:
                gpt_value += f"\n\nNavigation Alert: {alert}"
            
            # Add environment details
            weather = item.get("weather_condition", "Unknown")
            area = item.get("area_type", "Unknown")
            danger = item.get("danger_level", "Unknown")
            traffic = item.get("traffic_flow_rating", "Unknown")
            
            gpt_value += f"\n\nEnvironment Details:"
            gpt_value += f"\n- Weather: {weather}"
            gpt_value += f"\n- Area Type: {area}"
            gpt_value += f"\n- Danger Level: {danger}"
            gpt_value += f"\n- Traffic Flow: {traffic}"
            
            # Create VILA format entry
            entry = {
                "video": "./llava/data/registry/datasets/dataset/videos/" + video,
                "conversations": [
                    {
                        "from": "human",
                        "value": "I am a blind person walking. Please describe the current environment, identify any obstacles or hazards, and provide navigation guidance."
                    },
                    {
                        "from": "gpt",
                        "value": gpt_value
                    }
                ]
            }
            output.append(entry)
            
        except Exception as e:
            print(f"⚠️ Error processing item: {e}")
            skipped += 1
            continue

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=4)
    
    print(f"✅ Conversion completed:")
    print(f"  Converted: {len(output)} samples")
    print(f"  Skipped: {skipped} samples")
    print(f"  Output: {output_path}")
    
    # Print sample for verification
    if output:
        print(f"\n📋 Sample conversation:")
        sample = output[0]
        print(f"  Video: {sample['video']}")
        print(f"  Human: {sample['conversations'][0]['value'][:100]}...")
        print(f"  GPT: {sample['conversations'][1]['value'][:200]}...")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python convert_to_chat_template.py <input_json> <output_json>")
        print("Example: python convert_to_chat_template.py ground_truth.json converted.json")
        sys.exit(1)
    convert_to_dataset_format(sys.argv[1], sys.argv[2])