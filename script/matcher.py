import cv2
import base64
import json
import os
import re
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage

def encode_image_to_base64(image):
    _, buffer = cv2.imencode('.jpg', image)
    return base64.b64encode(buffer).decode('utf-8')

def clean_json_response(response_text):
    """
    Strips markdown code blocks (```json ... ```) from the LLM response.
    """
    cleaned = response_text.replace("```json", "").replace("```", "").strip()
    return cleaned

def analyze_video_content(video_path, checklist_items):
    """
    Scans a video and checks for items in the visual checklist.
    Returns a list of found matches.
    """
    video_name = os.path.basename(video_path)
    print(f"👁️  Scanning {video_name} for: {checklist_items}")
    
    # Initialize LLaVA
    llm = ChatOllama(model="llava", temperature=0)

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    # Scan every 2 seconds to be efficient
    scan_interval = 2.0 
    
    found_matches = []
    
    # Check if video opened successfully
    if not cap.isOpened():
        print(f"❌ Could not open video: {video_path}")
        return []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        # Get current timestamp
        current_timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
        
        # Only process if we are close to our interval (simple check)
        if int(current_timestamp) % scan_interval == 0 and int(current_timestamp * 10) % 10 == 0:
            
            # Resize for speed (480p is enough for AI to see)
            small_frame = cv2.resize(frame, (640, 360)) 
            img_base64 = encode_image_to_base64(small_frame)
            
            checklist_str = ", ".join(checklist_items)
            
            prompt = f"""
            Look at this image. Does it contain any of these specific scenes: {checklist_str}?
            
            If YES, return a JSON object with the matched scene and confidence.
            If NO, return {{ "matched_scene": "None" }}.
            
            Format:
            {{ "matched_scene": "exact string from list or None", "confidence": "high/low" }}
            """
            
            msg = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_base64}"}},
                ]
            )
            
            try:
                response = llm.invoke([msg])
                content = clean_json_response(response.content)
                
                # Parse JSON
                data = json.loads(content)
                
                if data.get("matched_scene") and data["matched_scene"] != "None":
                    match_data = {
                        "video_file": video_name,
                        "timestamp": round(current_timestamp, 2),
                        "scene": data["matched_scene"],
                        "confidence": data.get("confidence", "unknown")
                    }
                    print(f"   ✅ Match found: {match_data['scene']} at {match_data['timestamp']}s")
                    found_matches.append(match_data)
                    
            except Exception as e:
                # print(f"   Skipping frame due to error: {e}")
                pass

    cap.release()
    return found_matches