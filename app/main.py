import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal, get_db
from app.deps import get_current_user_optional
from app.models import Lead, User
from app.schemas import LeadCreate
from app.security import create_access_token, hash_password, verify_password
from app.telegram import notify_telegram

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.username == settings.admin_username).first():
            db.add(
                User(
                    username=settings.admin_username,
                    password_hash=hash_password(settings.admin_password),
                )
            )
            db.commit()
            log.info("Seeded admin user %s", settings.admin_username)
    finally:
        db.close()
    yield


app = FastAPI(title="Zayavka Demo", lifespan=lifespan)
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.post("/api/leads")
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    lead = Lead(name=payload.name, phone=payload.phone, service=payload.service)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    notify_telegram(lead.name, lead.phone, lead.service)
    return {"ok": True, "id": lead.id}


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html")


@app.post("/auth/login")
def login(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password_hash):
        return RedirectResponse(url="/login?error=1", status_code=303)
    token = create_access_token(user.username)
    resp = RedirectResponse(url="/admin", status_code=303)
    resp.set_cookie(
        "access_token",
        token,
        httponly=True,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60,
    )
    return resp


@app.get("/auth/logout")
def logout():
    resp = RedirectResponse(url="/login", status_code=303)
    resp.delete_cookie("access_token")
    return resp


@app.get("/admin", response_class=HTMLResponse)
def admin(
    request: Request,
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    leads = db.query(Lead).order_by(Lead.created_at.desc()).all()
    return templates.TemplateResponse(request, "admin.html", {"leads": leads, "user": user})


@app.post("/admin/{lead_id}/status")
def update_status(
    lead_id: int,
    status: str = Form(...),
    user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead.status = status
    db.commit()
    return RedirectResponse(url="/admin", status_code=303)
