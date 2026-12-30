import json
import re
import subprocess
from datetime import datetime
from pathlib import Path 

import pandas as pd

CLIP_DIR = Path(r"C:\Medal\Clips\Rocket League") # clip directory
SESSION_GAP_MIN = 15 # keeps track of how long betweeen a clip is considered as a break in session
CLIP_MAX_DURATION = 60 # max duration of short clip in seconds

def probe(path): 
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", # runs ffprobe to get details for a given clip 
         "-show_entries", "stream=width,height,r_frame_rate:format=duration",
         "-of", "json", str(path)], capture_output = True, text = True, check = True).stdout
    d = json.loads(out) # turns text retured into a dictionary
    s = d["streams"][0] # 's' holds: w, h and framerate
    num, den = s["r_frame_rate"].split("/") #frame rate is returned as 60/1 so split
    return int(s["width"]), int(s["height"]), int(num) / int(den), float(d["format"]["duration"])

rows = []
for p in sorted(CLIP_DIR.glob("*.mp4")):
    m = re.search(r"(\d{14})", p.stem) # search by year,month,day,hour,minute,second then millisecond
    ts = datetime.strptime(m.group(1), "%Y%m%d%H%M%S") if m else None
    w, h, fps, dur = probe(p)
    recording_type = "clip" if dur <= CLIP_MAX_DURATION else "session"
    rows.append(dict(path=str(p), recorded_at=ts, width = w, height = h, fps = fps, duration_s = dur, recording_type = recording_type))

df = pd.DataFrame(rows).sort_values("recorded_at").reset_index(drop = True) #puts clips in time order
gap = df["recorded_at"].diff() > pd.Timedelta(minutes=SESSION_GAP_MIN)
df["session_id"] = gap.cumsum() # counts breaks in clips to determine session

Path("data").mkdir(exist_ok=True)
df.to_csv("data/inventory.csv", index=False)

print(len(df), "clips,", round(df["duration_s"].sum() / 3600, 1), "hours,",
      df["session_id"].nunique(), "sessions")
print(df[["width", "height", "fps"]].value_counts())
print (df["recording_type"].value_counts())