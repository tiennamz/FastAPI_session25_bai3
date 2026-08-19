from fastapi import UploadFile, File, status, HTTPException
from typing import Optional
from datetime import datetime
import uuid
import os
import shutil

UPLOAD_DIRECTORY= 'storage/submissions'

assignments = {
    1: {
        "id": 1,
        "title": "FastAPI CRUD",
        "deadline": "2027-08-15T23:59:59",
        "allowed_extensions": ["zip", "pdf"],
        "max_size_mb": 20 * 1024 * 1024,
        "is_open": True,
    },

    2: {
        "id": 2,
        "title": "Python Final Project",
        "deadline": "2026-07-20T23:59:59",
        "allowed_extensions": ["zip"],
        "max_size_mb": 50 * 1024 * 1024,
        "is_open": False,
    },
}
count_upload = 0
def upload_assignment_service(
    student_id: str,
    student_name: str,
    assignment_id: int,
    note: Optional[str] = None,
    submission_file: UploadFile = File()
):
    global count_upload
    count_upload += 1 
    if count_upload == 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='You have run out of submission attempts.'
        )
    student_id = student_id.upper()
    if len(student_id) != 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='The ID must be 8 characters long.'
        )
        
    elif not student_id.startswith('SV') or not student_id.replace('SV', '').isdigit():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='The ID is not in the correct format.'
        )
        
    student_name = student_name.strip().title()
    if not student_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Full name empty.'
        )
    
    is_correct_assignment = False
    
    for ass in assignments.values():
        if assignment_id == ass.get('id'):
            is_correct_assignment = True
            
            allowed_extensions = ass.get('allowed_extensions')
            max_size_mb = ass.get('max_size_mb')
            
            if not ass.get('is_open'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail='This assignment is not yet open.'
                )
            elif datetime.now() > datetime.fromisoformat(ass.get('deadline')):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail='This assignment is overdue.'
                    )
                
        
    if not is_correct_assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Assignment not found'
        )
        
    if not submission_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Filename empty'
        )
    elif submission_file.size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Content file empty'
        )
    elif submission_file.filename.split('.')[-1].lower() not in allowed_extensions:
        print(allowed_extensions)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='The extension must belong to the list for each exercise.'
        )
    elif submission_file.size > max_size_mb:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The file size does not exceed the assignment's limit."
        )
        
    new_file_name = f'{student_id}_assignment_{assignment_id}_attempt_{count_upload}_{uuid.uuid4()}'
    
    folder_path = os.path.join(UPLOAD_DIRECTORY, f'assignment_{assignment_id}', student_id)
    file_path = os.path.join(folder_path, new_file_name)
    
    os.makedirs(folder_path, exist_ok=True)
    
    with open(file_path, 'wb') as buffer:
        shutil.copyfileobj(submission_file.file, buffer)
        
    file_url_path = file_path.replace(os.sep, '/')
    file_url = f'http://127.0.0.1:8000/{file_url_path}'
    
    return {
        "student_id": student_id,
        "assignment_id": assignment_id,
        "attempt": count_upload,
        "original_filename": submission_file.filename,
        "stored_filename": new_file_name,
        "file_size": submission_file.size,
        "submitted_at": datetime.now(),
        'file_url': file_url

    }