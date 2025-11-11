from fastapi import FastAPI, Request, HTTPException
import json

app = FastAPI()
DATA_FILE = "data.json"

keys = [
    "ai_key_new",
    "question_body",
    "A",
    "B",
    "C",
    "D",
    "E",
    "true_answer_corrected",
    "question_type",
    "question_type_manual",
    "where_to_use",
    "rating",
    "answer_explanation",
    "quality_check"
]

@app.post("/append_data")
async def append_data(request: Request):
    try:
        payload = await request.json()

        sample = {
            "id": payload['task']["data"]['qid'],
            "project": payload['project']['id'],
            "ai_key": None,
            "quality_check": "Yararlı",
            "A": "",
            "B": "",
            "C": "",
            "D": "",
            "E": "",
            "answer_explanation": None
        }

        if "annotation" in payload:
            for annotations in payload['annotation']['result']:
                from_name = annotations['from_name']
                _type = annotations['type']

                if from_name not in keys:
                    continue

                if _type=="choices":
                    if from_name=="where_to_use":
                        value = annotations['value']['choices']
                    else:
                        value = annotations['value']['choices'][0]
                elif _type=="rating":
                    value = annotations['value']['rating']
                elif _type=="textarea":
                    value = annotations['value']['text'][0]
                elif _type=="number":
                    value = annotations['value']['number']
                
                sample[from_name] = value

        if "question_type_manual" in sample:
            sample["question_type"] = sample['question_type_manual']
            del sample['question_type_manual']

        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if sample['quality_check'] == "Yararlı":
            data.append(sample)

        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

        return {"message": "Data appended successfully", "total_records": len(data)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
