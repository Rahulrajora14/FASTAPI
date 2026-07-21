from fastapi import FastAPI, path , HTTPException,query

app = FastAPI()

def loaddata():
    with open("pateint.json", "r") as f:
        data = json.load(f)

@app.get("/")
def hello():
    return {"message": "patient management system API"}

@app.get("/about")
def about():
    return {"message": "A fully functional ap that manges pateient records"}

@app.get("/patients")
def view():
        
    data = loaddata()
    return data

@app.get("/patients/{id}")
def view_patient(id: str = path (..., description = " the id of the patient to view",example = 'P001')):
    data = loaddata()
    if id in data:
        return data[id]
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/sort")
def sort(
    sort_by: str = query(..., description="The field to sort by", example="name"),
    order: str = query("asc", description="The order of sorting (asc or desc)", example="asc")
):
  valid_sort_fields = ["height", "weight", "bmi"]

  if sort_by not in valid_sort_fields:
    raise HTTPException(status_code=400, detail=f"Invalid sort field. Valid fields are: {', '.join(valid_sort_fields)}")
  
  if order not in ["asc", "desc"]:
    raise HTTPException(status_code=400, detail="Invalid order. Valid values are: 'asc' or 'desc'")
  
  sort_order = True if order == "desc" else False

  data = loaddata()
  sorted_data = sorted(data.values(), key=lambda x: x[sort_by], reverse=sort_order)
  return sorted_data