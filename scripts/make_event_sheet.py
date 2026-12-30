from pathlib import Path

import pandas as pd

# load the exisiting recording inventory 
inventory = pd.read_csv("data/inventory.csv")

# select short clips for intial labelling 

clips = inventory[inventory["recording_type"] == "clip"]

# create event labelling spreadsheet
events = pd.DataFrame({
    "clip_file": clips["path"],
    "session_id": clips["session_id"],
    "event_time_s": "",
    "label": "",
    "notes": ""
})

# create the labels directory if it doesn't exist
Path("labels").mkdir(exist_ok=True)

# set output directory 
output = Path("labels/events.csv")

# prevent accidentally overwriting exisiting annotations 
if output.exists():
    print("Event sheet already exists. No changes made.")
else: 
    events.to_csv(output, index=False)
    print(len(events), "clips ready for labelling")