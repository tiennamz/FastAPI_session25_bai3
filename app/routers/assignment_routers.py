from fastapi import APIRouter, status, Form, UploadFile, File
from typing import Optional
from app.services.assignment_services import upload_assignment_service

router = APIRouter(prefix='/assignments', tags=['assignments'])

@router.post('/')
def upload_assignment(
    student_id: str = Form(),
    student_name: str = Form(),
    assignment_id: int = Form(),
    note: Optional[str] = Form(),
    submission_file: UploadFile = File()
    
):
    file = upload_assignment_service(
        student_id,
        student_name,
        assignment_id,
        note,
        submission_file,
    )
    
    return {
        "success": True,
        "message": "Submission uploaded successfully",
        "data": {
            "student_id": file['student_id'],
            "assignment_id": file['assignment_id'],
            "attempt": file['attempt'],
            "original_filename": file['original_filename'],
            "stored_filename": file['stored_filename'],
            "file_size": file['file_size'],
            "submitted_at": file['submitted_at'],
            'file_url': file['file_url']
        }
    }
