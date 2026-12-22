"""Change menu order while preserving every labeled request and tool description."""
import json
from pathlib import Path
import study
from model_setup import load_model, torch

tok, model, system = load_model()
ids = [tok.encode(letter, add_special_tokens=False) for letter in study.LABELS]
assert all(len(seq) == 1 for seq in ids)
tokens = [seq[0] for seq in ids]
cases = list(study.cases())
pairs = list(zip(study.INTENTS.items(),study.DESCRIPTIONS))
out = {"environment":system, "fields":["case_id","target","plain","detailed"], "rotations":[]}
with torch.inference_mode():
    for offset in range(6):
        order = pairs[offset:] + pairs[:offset]
        study.INTENTS = dict(pair[0] for pair in order)
        study.DESCRIPTIONS = [pair[1] for pair in order]
        tools = list(study.INTENTS)
        rows = []
        for key,request,target,ref in cases:
            predictions = []
            for detailed in (False,True):
                prompt = study.prompt(request,detailed)
                x = tok.apply_chat_template([{"role":"user","content":prompt}],
                                             add_generation_prompt=True,return_tensors="pt")
                logits = model(input_ids=x).logits[0,-1,tokens]
                predictions.append(tools[logits.argmax().item()])
            rows.append([key,target,*predictions])
        print("Rotation",offset,tools[0],"correct",[sum(r[j]==r[1] for r in rows) for j in [2,3]],flush=True)
        out["rotations"].append(dict(menu=tools,rows=rows))
Path("measured-rotation.json").write_text(json.dumps(out, separators=(",",":"))+"\n")
