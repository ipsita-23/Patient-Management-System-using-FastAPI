from fastapi import FastAPI, Path, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json
app = FastAPI()
def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data
def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data,f)
@app.get("/")
def hello():
    return {'message': 'Patient Management System API'}

@app.get('/about')
def about():
    return {'message': 'A fully functional API to manage your patient records'}

@app.get('/view')
def view():
    data=load_data()
    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str=Path(...,description="Patient ID is required", example='P001')):
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    else:
        raise HTTPException(status_code=404, detail='Patient not found')
class Patient(BaseModel):
    id: Annotated[str, Field(..., description='ID of the patient', example='P001')]
    name: Annotated[str, Field(..., description='Name of the patient', example='John')]
    city:Annotated[str, Field(...,description='City of the patient', example='Haryana')]
    age:Annotated[int, Field(..., gt=0,lt=120, description='Age of the patient')]
    gender:Annotated[Literal['male','female','others'], Field(..., description='Gender of the patient', example='Male')]
    height: Annotated[float, Field(..., gt=0, description='Height of the patient in metres')]
    weight: Annotated[float, Field(..., gt=0, description='Weight of the patient in kg')]
    @computed_field
    @property
    def bmi(self)->float:
        return round(self.weight / (self.height ** 2), 2)
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif 18.5 <= self.bmi < 25:
            return 'Normal weight'
        elif 25 <= self.bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'
class PatientUpdate(BaseModel):
    name:Annotated[Optional[str],Field(default=None)]
    city:Annotated[Optional[str],Field(default=None)]
    age:Annotated[Optional[int],Field(default=None, gt=0)]
    gender:Annotated[Optional[Literal['male','female','others']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]           
    weight: Annotated[Optional[float], Field(default=None, gt=0)]
@app.post('/create')
def create_patient(patient: Patient):
    data=load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail='Patient already exists')
    data[patient.id]=patient.model_dump(exclude=['id'])
    save_data(data)
    return JSONResponse(status_code=201, content={'message':'Patient created successfully'})
    
@app.put('/edit/{patient_id}')
def update_patient(patient_id:str, patient_update:PatientUpdate):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    existing_patient=data[patient_id]
    updated_patient=patient_update.model_dump(exclude_unset=True)  
    for key,value in updated_patient.items():
        existing_patient[key]=value
    existing_patient['id']=patient_id
    try:
        patient2=Patient(**existing_patient)
    except Exception as e:
        raise HTTPException(status_code=400, detail='Invalid patient data')
    existing_patient=patient2.model_dump(exclude='id')
    data[patient_id]=existing_patient
    save_data(data)
    return JSONResponse(status_code=200, content={'message':'Patient updated successfully'})
@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200, content={'message':'Patient deleted successfully'})