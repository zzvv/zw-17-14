from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.database import engine, Base
from app.core.config import settings
from app.routers import auth, users, community, house, fee, repair, announcement, visitor, dashboard
import os

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="智慧物业平台", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(community.router, prefix="/api/communities", tags=["小区"])
app.include_router(house.router, prefix="/api/houses", tags=["房屋"])
app.include_router(fee.router, prefix="/api/fees", tags=["收费"])
app.include_router(repair.router, prefix="/api/repairs", tags=["报修"])
app.include_router(announcement.router, prefix="/api/announcements", tags=["公告"])
app.include_router(visitor.router, prefix="/api/visitors", tags=["访客"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["看板"])

@app.get("/")
def root():
    return {"message": "智慧物业平台 API"}
