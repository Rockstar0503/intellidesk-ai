"""Screenshots and PDFs on tickets. Files are kept in the database."""
from pathlib import PurePath

from fastapi import APIRouter, Depends, HTTPException, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.tickets import record, visible_ticket
from app.core.database import get_db
from app.core.security import current_user
from app.models import Attachment, User

router = APIRouter(prefix="/tickets", tags=["attachments"])
MAX_BYTES = 5 * 1024 * 1024
# The first bytes prove the real file type; a file name can lie
TYPES = {b"\x89PNG": "image/png", b"\xff\xd8\xff": "image/jpeg", b"%PDF": "application/pdf"}


@router.post("/{ticket_id}/attachments", status_code=201)
def upload(ticket_id: int, file: UploadFile,
           user: User = Depends(current_user), db: Session = Depends(get_db)):
    ticket = visible_ticket(ticket_id, user, db)
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The file must be 5 MB or smaller")
    kind = next((mime for start, mime in TYPES.items() if data.startswith(start)), None)
    if not kind:
        raise HTTPException(415, "Only PNG, JPG and PDF files are allowed")
    name = PurePath(file.filename or "file").name[:150]
    db.add(Attachment(ticket_id=ticket.id, filename=name, content_type=kind, data=data))
    record(ticket, user, f"Attached {name}", db)
    db.commit()
    return {"message": "Uploaded"}


@router.get("/{ticket_id}/attachments")
def list_files(ticket_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    visible_ticket(ticket_id, user, db)
    query = select(Attachment.id, Attachment.filename).where(Attachment.ticket_id == ticket_id)
    return [{"id": i, "filename": n} for i, n in db.execute(query)]


@router.get("/{ticket_id}/attachments/{file_id}")
def download(ticket_id: int, file_id: int,
             user: User = Depends(current_user), db: Session = Depends(get_db)):
    visible_ticket(ticket_id, user, db)
    item = db.get(Attachment, file_id)
    if not item or item.ticket_id != ticket_id:
        raise HTTPException(404, "File not found")
    return Response(item.data, media_type=item.content_type,
                    headers={"X-Content-Type-Options": "nosniff"})
