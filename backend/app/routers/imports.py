from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.csv_import import EXPECTED_COLUMNS, ImportKind, import_csv

router = APIRouter(prefix="/import", tags=["import"])


@router.post("/{kind}")
async def import_csv_endpoint(kind: ImportKind, file: UploadFile, db: Session = Depends(get_db)):
    if kind not in EXPECTED_COLUMNS:
        raise HTTPException(status_code=400, detail=f"Unknown import kind '{kind}'")
    content = (await file.read()).decode("utf-8-sig")
    try:
        count = import_csv(db, kind, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"imported": count}
