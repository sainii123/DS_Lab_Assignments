from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import pandas as pd
from pathlib import Path

app = FastAPI()

# Path to CSV file
CSV_FILE = Path(__file__).parent / "coursera_courses_detailed.csv"

# Function to load courses from CSV
def load_courses():
    try:
        df = pd.read_csv(CSV_FILE)
        df.columns = [col.strip().replace(" ", "_") for col in df.columns]
        return df.fillna("null").to_dict(orient="records")
    except FileNotFoundError:
        # Create empty CSV if it doesn't exist
        pd.DataFrame(columns=[
            "Title", "URL", "Rating", "Reviews",
            "Level", "Duration", "Professional_Certificate", "Skillset"
        ]).to_csv(CSV_FILE, index=False)
        return []
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return []

# Function to save courses to CSV
def save_to_csv(courses):
    try:
        pd.DataFrame(courses).to_csv(CSV_FILE, index=False)
    except Exception as e:
        print(f"Error saving CSV: {e}")

# Pydantic model
class Course(BaseModel):
    Title: str
    URL: str
    Rating: Optional[str] = "null"
    Reviews: Optional[str] = "null"
    Level: Optional[str] = "null"
    Duration: Optional[str] = "null"
    Professional_Certificate: Optional[str] = "null"
    Skillset: Optional[str] = "null"

# Root endpoint
@app.get("/")
def root():
    return {"message": "API is working!"}

# GET all courses
@app.get("/courses")
def get_courses():
    courses = load_courses()
    return courses

# GET course by title
@app.get("/courses/{title}")
def get_course(title: str):
    courses = load_courses()
    for course in courses:
        if course["Title"].lower() == title.lower():
            return course
    raise HTTPException(status_code=404, detail="Course not found")

# POST - Add a new course
@app.post("/courses")
def create_course(course: Course):
    courses = load_courses()
    if any(c["Title"].lower() == course.Title.lower() for c in courses):
        raise HTTPException(status_code=400, detail="Course already exists")
    courses.append(course.dict())
    save_to_csv(courses)
    return {"message": "Course added successfully"}

# PUT - Update existing course
@app.put("/courses/{title}")
def update_course(title: str, updated_course: Course):
    courses = load_courses()
    for i, course in enumerate(courses):
        if course["Title"].lower() == title.lower():
            courses[i] = updated_course.dict()
            save_to_csv(courses)
            return {"message": "Course updated successfully"}
    raise HTTPException(status_code=404, detail="Course not found")

# DELETE - Delete a course
@app.delete("/courses/{title}")
def delete_course(title: str):
    courses = load_courses()
    for i, course in enumerate(courses):
        if course["Title"].lower() == title.lower():
            courses.pop(i)
            save_to_csv(courses)
            return {"message": "Course deleted successfully"}
    raise HTTPException(status_code=404, detail="Course not found")
