from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(title="Hệ thống Quản lý Khóa học PTIT")

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000.0},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000.0},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000.0}
]

class CourseSchema(BaseModel):
    id: int
    code: str
    name: str
    duration: int
    fee: float

class CourseCreateUpdate(BaseModel):
    code: str = Field(..., min_length=1, description="Mã khóa học không được rỗng")
    name: str = Field(..., min_length=1, description="Tên khóa học không được để rỗng")
    duration: int = Field(..., gt=0, description="Thời lượng phải lớn hơn 0")
    fee: float = Field(..., ge=0, description="Học phí phải lớn hơn hoặc bằng 0")

@app.post("/courses", response_model=CourseSchema, status_code=status.HTTP_201_CREATED)
def create_course(course_input: CourseCreateUpdate):
    if any(c["code"].upper() == course_input.code.upper() for c in courses):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mã khóa học '{course_input.code}' đã tồn tại"
        )
        
    new_id = max([c["id"] for c in courses], default=0) + 1
    new_course = {
        "id": new_id,
        "code": course_input.code.upper(),
        "name": course_input.name,
        "duration": course_input.duration,
        "fee": course_input.fee
    }
    courses.append(new_course)
    return new_course


@app.get("/courses", response_model=List[CourseSchema])
def get_all_or_filter_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo name hoặc code"),
    min_fee: Optional[float] = Query(None, description="Lọc học phí từ mức này trở lên"),
    max_fee: Optional[float] = Query(None, description="Lọc học phí nhỏ hơn hoặc bằng mức này")
):
    filtered_courses = courses
    
    if keyword:
        kw = keyword.lower()
        filtered_courses = [
            c for c in filtered_courses 
            if kw in c["name"].lower() or kw in c["code"].lower()
        ]
        
    if min_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] >= min_fee]
        
    if max_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] <= max_fee]
        
    return filtered_courses


@app.get("/courses/{course_id}", response_model=CourseSchema)
def get_course_detail(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")


@app.put("/courses/{course_id}", response_model=CourseSchema)
def update_course(course_id: int, course_input: CourseCreateUpdate):
    target_course = None
    for course in courses:
        if course["id"] == course_id:
            target_course = course
            break
            
    if not target_course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
        
    if any(c["code"].upper() == course_input.code.upper() and c["id"] != course_id for c in courses):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mã khóa học '{course_input.code}' đã bị trùng với khóa học khác"
        )
        
    target_course["code"] = course_input.code.upper()
    target_course["name"] = course_input.name
    target_course["duration"] = course_input.duration
    target_course["fee"] = course_input.fee
    
    return target_course


@app.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(course_id: int):
    global courses
    for i, course in enumerate(courses):
        if course["id"] == course_id:
            courses.pop(i)
            return None 
            
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")