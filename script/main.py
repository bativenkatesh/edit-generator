from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import shutil
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'scripts'))

from trends_agent import analyze_trend   #
from matcher import analyze_video_content # Your LLaVA Vision Agent

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploaded_videos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/analyze-trend")
async def analyze_trend_endpoint(
    videos: List[UploadFile] = File(...),
    trend_query: str = Form(...)
):
    saved_paths = []

    # 1. SAVE VIDEOS
    print("📥 Saving videos...")
    for video in videos:
        file_location = f"{UPLOAD_DIR}/{video.filename}"
        await video.seek(0)
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(video.file, buffer)
        saved_paths.append(file_location)

    # 2. GET TREND RECIPE (Llama 3)
    print(f"🤖 Agent researching trend: '{trend_query}'...")
    try:
        trend_recipe = analyze_trend(trend_query)
        print("✅ Recipe Generated.")
    except Exception as e:
        return {"error": f"Trend Agent failed: {str(e)}"}

    # Extract the visual checklist from the recipe
    visual_checklist = trend_recipe.get("visual_checklist", [])
    
    # If agent didn't give a checklist, make a basic one from query
    if not visual_checklist:
        visual_checklist = [trend_query]

    # 3. SCAN VIDEOS FOR MATCHES (LLaVA)
    print(f"👁️  Vision Agent scanning {len(saved_paths)} videos for {visual_checklist}...")
    
    all_found_clips = []
    
    for video_path in saved_paths:
        matches = analyze_video_content(video_path, visual_checklist)
        all_found_clips.extend(matches)

    print(f"🎬 Done! Found {len(all_found_clips)} usable clips.")

    # 4. RETURN FINAL PLAN
    return {
        "status": "success",
        "trend_analysis": trend_recipe,
        "found_clips": all_found_clips
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)