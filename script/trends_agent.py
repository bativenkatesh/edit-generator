import yt_dlp
import json
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

def search_trend_videos(query, max_results=5):
    """
    Uses yt-dlp to search for 'N' videos and extract metadata.
    """
    print(f"🕵️‍♀️ Agent searching for videos related to: '{query}'...")
    
    ydl_opts = {
        'quiet': True,
        'extract_flat': True, 
        'force_generic_extractor': False,
        'default_search': f'ytsearch{max_results}:', 
    }

    video_data = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # Search for shorts/reels context
        result = ydl.extract_info(query + " shorts", download=False)
        
        if 'entries' in result:
            for entry in result['entries']:
                video_data.append({
                    "title": entry.get('title'),
                    "duration": entry.get('duration'),
                    "view_count": entry.get('view_count'),
                })
    
    return video_data

def generate_trend_recipe(trend_query, video_data):
    """
    Uses LOCAL Ollama (Llama3.1) to analyze metadata and create a 'Director's Recipe'.
    """
    print("🧠 Local Llama is thinking...")
    
    # Initialize Local Ollama
    llm = ChatOllama(model="llama3.1:latest", temperature=0.7)
    
    template = """
    You are an expert Viral Video Director. 
    The user wants to make a video based on the trend: "{trend_query}".
    
    Here is data on the top viral videos for this trend:
    {video_data_json}
    
    TASK:
    Based on this data, create a "Edit Recipe" JSON.
    1. Identify the Vibe (e.g., High Energy, Sad, Luxury).
    2. Identify the likely Audio style.
    3. Describe the Visuals needed.

    IMPORTANT: Return ONLY raw JSON. Do not include markdown formatting like ```json. Do not say "Here is the JSON". Just the JSON.
    
    Format:
    {{
      "vibe": "string",
      "audio_suggestion": "string",
      "visual_checklist": ["shot 1 description", "shot 2 description"],
      "editing_style": "string"
    }}
    """
    
    prompt = PromptTemplate(
        input_variables=["trend_query", "video_data_json"],
        template=template
    )
    
    # --- FIX IS HERE: Use Pipe Syntax (|) instead of LLMChain ---
    chain = prompt | llm | StrOutputParser()
    
    # Run the chain using .invoke()
    response = chain.invoke({
        "trend_query": trend_query, 
        "video_data_json": json.dumps(video_data, indent=2)
    })
    
    # Simple cleanup in case the model adds markdown ticks
    cleaned_response = response.strip().replace("```json", "").replace("```", "")
    
    return cleaned_response

# Main Function to be called by main.py
def analyze_trend(trend_query):
    # 1. Search for N videos
    raw_data = search_trend_videos(trend_query, max_results=5)
    
    # 2. Study them and generate a recipe
    recipe_json_str = generate_trend_recipe(trend_query, raw_data)
    
    try:
        return json.loads(recipe_json_str)
    except json.JSONDecodeError:
        print("⚠️ Model returned invalid JSON. Returning raw string.")
        return {"raw_output": recipe_json_str, "error": "JSON Parse Error"}
