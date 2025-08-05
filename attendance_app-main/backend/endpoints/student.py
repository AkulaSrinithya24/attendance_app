from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
import base64
import cv2
import numpy as np
from models.student import Student
from models.customer import Customer
from schemas.student import StudentCreate, StudentBase, StudentOut
from database import SessionLocal
import sys
import os

# Add the root path (parent of backend/) to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from datascience.Validation_Encodings import register_face, verify_face

router = APIRouter(prefix="/student", tags=["Student API"])

# ---------- Pydantic Model for Image Upload ----------
class ImageUpload(BaseModel):
    image_base64: str

# ---------- Face Detection Function ----------
def detect_single_face(image_bytes):
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return False
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    return len(faces) == 1

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ✅ Create Student
@router.post("/students/{customer_id}", response_model=StudentOut)
def create_student(customer_id: int, student_data: StudentCreate, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.ID == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="No customer available for the given ID")
    if customer.CustomerType != "student":
        raise HTTPException(status_code=400, detail="This customer is not of type 'student'")
    if db.query(Student).filter(Student.StudentID == customer_id).first():
        raise HTTPException(status_code=400, detail="Student record already exists for this customer")
    
    db_student = Student(StudentID=customer_id, **student_data.dict())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

# ✅ Get Student by ID
@router.get("/students/{customer_id}", response_model=StudentOut)
def get_student(customer_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.StudentID == customer_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student details not found for this customer ID")
    return student

# ✅ Update Student
@router.put("/students/{customer_id}", response_model=StudentOut)
def update_student(customer_id: int, updated_data: StudentBase, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.StudentID == customer_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found for this customer ID")
    for key, value in updated_data.dict().items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    return student

# ✅ Delete Student
@router.delete("/students/{customer_id}")
def delete_student(customer_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.StudentID == customer_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found for this customer ID")
    db.delete(student)
    db.commit()
    return {"message": "Student record deleted successfully"}

@router.post("/verify-face/{customer_id}")
def verify_face_data(customer_id: int, data: ImageUpload):
    """
    Register a student's face by validating a base64 image string.
    """
    try:
        list_of_items = data.image_base64.split(",")
        if len(list_of_items)>1:
            image_data = list_of_items[1]
        else:
            image_data = list_of_items[0]
        is_valid, msg = verify_face(image_data, customer_id)

        if not is_valid:
            raise HTTPException(status_code=400, detail=msg)

        print("Face registration successful")
        return {
        "status": "success",
        "message": msg,
        "customer_id": customer_id
    }

    except HTTPException as http_error:
        raise http_error
    except Exception as e:
        print(f"Unexpected error during face verification. {str(e)}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

    

@router.post("/register-face/{customer_id}")
def register_face_data(customer_id: int, data: ImageUpload):
    """
    Register a student's face by validating a base64 image string.
    """
    try:
        # Step 3: Call the register_face logic
        list_of_items = data.image_base64.split(",")
        if len(list_of_items)>1:
            image_data = list_of_items[1]
        else:
            image_data = list_of_items[0]
        
        is_valid, msg = register_face(image_data, customer_id)   

        if not is_valid:
            raise HTTPException(status_code=400, detail=msg)
        
        return {
            "status": "success",
            "message": msg,
            "customer_id": customer_id
        }

        
    except HTTPException as http_error:
        raise http_error
    except Exception as e:
        print(f"Unexpected error during face verification. {str(e)}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

    

