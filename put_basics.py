from fastapi import FastAPI, path , HTTPException,query
from pydantic import BaseModel, Field, computed_field
import json
from typing import Annotated, Optional

app = FastAPI()

class Patient(BaseModel):
    name: Annotated[str, Field(..., description="The name of the patient")]
    age: Annotated[int, Field(..., gt=0, description="The age of the patient (must be greater than 0)")]
    height: Annotated[float, Field(..., gt=0, description="The height of the patient in meters (must be greater than 0)")]
    weight: Annotated[float, Field(..., gt=0, description="The weight of the patient in kilograms (must be greater than 0)")]
    bmi : Annotated[float, Field(..., gt=0, description="The BMI of the patient (must be greater than 0)")]


    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)       
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 25:
            return "Normal weight"
        elif 25 <= self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"



class Patientupdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None , gt=0)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]
    gender: Annotated[Optional[str], Field(default=None)]


def loaddata():
    with open("pateint.json", "r") as f:
        return json.load(f)

def save_data(data):
    with open("pateint.json", "w") as f:
        json.dump(data, f, indent=4)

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

@app.put("/patients/{id}")
def update_patient(id: str, patient_update: Patientupdate):
    data = loaddata()
    if id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    patient_data = data[id]

    # Update the patient data with the provided fields
    update_data = patient_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        patient_data[key] = value

    # Recalculate BMI if height or weight is updated
    if "height" in update_data or "weight" in update_data:
        height = patient_data.get("height")
        weight = patient_data.get("weight")
        if height and weight:
            patient_data["bmi"] = round(weight / (height ** 2), 2)

    # Save the updated data back to the JSON file
    with open("pateint.json", "w") as f:
        json.dump(data, f, indent=4)

    return {"message": "Patient updated successfully", "patient": patient_data}

@app.delete("/patients/{id}")
def delete_patient(id:str):
    data = loaddata()
    if id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    del data[id]

    save_data(data)

    return {"message": "Patient deleted successfully"}