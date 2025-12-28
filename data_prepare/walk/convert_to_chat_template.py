# """
# Convert walk dataset to VILA chat template format.

# Converts the ground truth data into the conversation format
# expected by VILA for vision-language model training.
# """

# import json
# import sys

# def convert_to_dataset_format(input_path, output_path):
#     """
#     Convert ground truth to VILA chat template format.
    
#     Args:
#         input_path: Path to ground_truth.json
#         output_path: Path to save converted.json
#     """
#     with open(input_path, 'r') as f:
#         data = json.load(f)

#     output = []
#     skipped = 0
    
#     print(f"📝 Converting {len(data)} samples to chat template format...")
    
#     for item in data:
#         try:
#             # Get video path
#             video = item.get("video", item.get("video_path", ""))
#             if video.startswith("./"):
#                 video = video[2:]
            
#             # Get labels - combine summary and alert
#             summary = item.get("summary", "")
#             alert = item.get("alert", "")
            
#             # Build comprehensive response
#             gpt_value = summary
#             if alert:
#                 gpt_value += f"\n\nNavigation Alert: {alert}"
            
#             # Add environment details
#             weather = item.get("weather_condition", "Unknown")
#             area = item.get("area_type", "Unknown")
#             danger = item.get("danger_level", "Unknown")
#             traffic = item.get("traffic_flow_rating", "Unknown")
            
#             gpt_value += f"\n\nEnvironment Details:"
#             gpt_value += f"\n- Weather: {weather}"
#             gpt_value += f"\n- Area Type: {area}"
#             gpt_value += f"\n- Danger Level: {danger}"
#             gpt_value += f"\n- Traffic Flow: {traffic}"
            
#             # Create VILA format entry
#             entry = {
#                 "video": "./llava/data/registry/datasets/dataset/videos/" + video,
#                 "conversations": [
#                     {
#                         "from": "human",
#                         "value": "I am a blind person walking. Please describe the current environment, identify any obstacles or hazards, and provide navigation guidance."
#                     },
#                     {
#                         "from": "gpt",
#                         "value": gpt_value
#                     }
#                 ]
#             }
#             output.append(entry)
            
#         except Exception as e:
#             print(f"⚠️ Error processing item: {e}")
#             skipped += 1
#             continue

#     with open(output_path, 'w') as f:
#         json.dump(output, f, indent=4)
    
#     print(f"✅ Conversion completed:")
#     print(f"  Converted: {len(output)} samples")
#     print(f"  Skipped: {skipped} samples")
#     print(f"  Output: {output_path}")
    
#     # Print sample for verification
#     if output:
#         print(f"\n📋 Sample conversation:")
#         sample = output[0]
#         print(f"  Video: {sample['video']}")
#         print(f"  Human: {sample['conversations'][0]['value'][:100]}...")
#         print(f"  GPT: {sample['conversations'][1]['value'][:200]}...")

# if __name__ == "__main__":
#     if len(sys.argv) != 3:
#         print("Usage: python convert_to_chat_template.py <input_json> <output_json>")
#         print("Example: python convert_to_chat_template.py ground_truth.json converted.json")
#         sys.exit(1)
#     convert_to_dataset_format(sys.argv[1], sys.argv[2])








"""
Convert walk dataset to VILA chat template format.

Converts the ground truth data into the conversation format
expected by VILA for vision-language model training.

Uses only the "alter" (alert) field for training responses.
"""

import json
import sys

# The specific prompt for blind assistance navigation
NAVIGATION_PROMPT = (
    "Given the visual input from the user's forward perspective, generate exactly one short sentence "
    "to guide a visually impaired user by identifying critical obstacles or landmarks, describing their "
    "locations using clock directions relative to the user (12 o'clock is straight ahead), including "
    "relevant details such as size, material, or distance, and giving one clear action, while prioritizing "
    "immediate safety and avoiding any extra explanation."
)

def convert_to_dataset_format(input_path, output_path):
    """
    Convert ground truth to VILA chat template format.
    
    Uses only the "alter" (alert) field for the GPT response.
    Only includes samples that have videos downloaded (non-empty video_path).
    
    Args:
        input_path: Path to ground_truth.json
        output_path: Path to save converted.json
    """
    with open(input_path, 'r') as f:
        data = json.load(f)

    output = []
    skipped_no_video = 0
    skipped_no_alter = 0
    
    print(f"📝 Converting {len(data)} samples to chat template format...")
    print(f"📋 Using navigation prompt for training")
    print(f"🎯 Using only 'alter' field for responses")
    
    for item in data:
        try:
            # Check if video was downloaded (video_path is not empty)
            video_path = item.get("video_path", "")
            if not video_path:
                skipped_no_video += 1
                continue
            
            # Get video filename
            video_filename = item.get("video", "")
            if not video_filename:
                # Extract from video_path
                video_filename = video_path.split("/")[-1] if "/" in video_path else video_path.split("\\")[-1]
            
            # Ensure .mp4 extension
            if not video_filename.endswith('.mp4'):
                video_filename = video_filename + '.mp4'
            
            # Get the alter (alert) field only
            alter = item.get("alert", item.get("alter", ""))
            
            # Skip entries without alter field
            if not alter or alter.strip() == "":
                skipped_no_alter += 1
                continue
            
            # Use alter as the response (clean it up)
            gpt_value = alter.strip()
            
            # Create VILA format entry
            entry = {
                "video": f"videos/{video_filename}",
                "conversations": [
                    {
                        "from": "human",
                        "value": f"<video>\n{NAVIGATION_PROMPT}"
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
            continue

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=4)
    
    print(f"\n✅ Conversion completed:")
    print(f"  Converted: {len(output)} samples")
    print(f"  Skipped (no video): {skipped_no_video} samples")
    print(f"  Skipped (no alter): {skipped_no_alter} samples")
    print(f"  Output: {output_path}")
    
    # Print sample for verification
    if output:
        print(f"\n📋 Sample conversation:")
        sample = output[0]
        print(f"  Video: {sample['video']}")
        print(f"  Human prompt: {sample['conversations'][0]['value'][:100]}...")
        print(f"  GPT (alter): {sample['conversations'][1]['value']}")
        
        # Show a few more examples
        print(f"\n📋 More example responses (alter field):")
        for i, entry in enumerate(output[:5]):
            print(f"  {i+1}. {entry['conversations'][1]['value']}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python convert_to_chat_template.py <input_json> <output_json>")
        print("Example: python convert_to_chat_template.py ground_truth.json converted.json")
        sys.exit(1)
    convert_to_dataset_format(sys.argv[1], sys.argv[2])