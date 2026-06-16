from sqlalchemy import Column, Integer, String, DateTime, DECIMAL, Text, Boolean, ForeignKey, Enum, func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    STAFF = "staff"
    OWNER = "owner"

class BillStatus(str, enum.Enum):
    UNPAID = "unpaid"
    PAID = "paid"
    OVERDUE = "overdue"

class RepairStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CLOSED = "closed"

class VisitorStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CHECKED_IN = "checked_in"
    CHECKED_OUT = "checked_out"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    role = Column(Enum(UserRole), default=UserRole.STAFF)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

class Community(Base):
    __tablename__ = "communities"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    address = Column(String(255))
    total_buildings = Column(Integer, default=0)
    total_houses = Column(Integer, default=0)
    manager_name = Column(String(50))
    manager_phone = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())
    buildings = relationship("Building", back_populates="community")

class Building(Base):
    __tablename__ = "buildings"
    id = Column(Integer, primary_key=True, index=True)
    community_id = Column(Integer, ForeignKey("communities.id"), nullable=False)
    name = Column(String(50), nullable=False)
    unit_count = Column(Integer, default=1)
    floors = Column(Integer, default=1)
    houses_per_floor = Column(Integer, default=4)
    created_at = Column(DateTime, server_default=func.now())
    community = relationship("Community", back_populates="buildings")
    houses = relationship("House", back_populates="building")

class House(Base):
    __tablename__ = "houses"
    id = Column(Integer, primary_key=True, index=True)
    community_id = Column(Integer, ForeignKey("communities.id"), nullable=False)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)
    unit_no = Column(String(20), nullable=False)
    floor = Column(Integer, nullable=False)
    room_no = Column(String(20), nullable=False)
    area_sqm = Column(DECIMAL(10, 2), default=0)
    owner_name = Column(String(50))
    owner_phone = Column(String(20))
    owner_id_card = Column(String(30))
    is_occupied = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    building = relationship("Building", back_populates="houses")
    community = relationship("Community")

class FeeItem(Base):
    __tablename__ = "fee_items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    fee_type = Column(String(30), nullable=False)
    unit_price = Column(DECIMAL(10, 2), default=0)
    unit = Column(String(20), default="月")
    billing_cycle = Column(String(20), default="monthly")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

class Bill(Base):
    __tablename__ = "bills"
    id = Column(Integer, primary_key=True, index=True)
    bill_no = Column(String(50), unique=True, nullable=False)
    community_id = Column(Integer, ForeignKey("communities.id"), nullable=False)
    house_id = Column(Integer, ForeignKey("houses.id"), nullable=False)
    fee_item_id = Column(Integer, ForeignKey("fee_items.id"), nullable=False)
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    paid_amount = Column(DECIMAL(10, 2), default=0)
    late_fee = Column(DECIMAL(10, 2), default=0)
    status = Column(Enum(BillStatus), default=BillStatus.UNPAID)
    due_date = Column(DateTime, nullable=False)
    paid_at = Column(DateTime)
    remark = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    house = relationship("House")
    fee_item = relationship("FeeItem")
    community = relationship("Community")

class RepairOrder(Base):
    __tablename__ = "repair_orders"
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, nullable=False)
    community_id = Column(Integer, ForeignKey("communities.id"), nullable=False)
    house_id = Column(Integer, ForeignKey("houses.id"), nullable=False)
    reporter_name = Column(String(50))
    reporter_phone = Column(String(20))
    category = Column(String(50))
    description = Column(Text, nullable=False)
    images = Column(Text)
    status = Column(Enum(RepairStatus), default=RepairStatus.PENDING)
    assignee_id = Column(Integer, ForeignKey("users.id"))
    estimated_cost = Column(DECIMAL(10, 2), default=0)
    actual_cost = Column(DECIMAL(10, 2), default=0)
    completed_at = Column(DateTime)
    rating = Column(Integer)
    feedback = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    community = relationship("Community")
    house = relationship("House")
    assignee = relationship("User")
    photos = relationship("RepairPhoto", back_populates="repair_order", cascade="all, delete-orphan")
    status_history = relationship("RepairStatusHistory", back_populates="repair_order", cascade="all, delete-orphan")
    materials = relationship("RepairMaterial", back_populates="repair_order", cascade="all, delete-orphan")
    labors = relationship("RepairLabor", back_populates="repair_order", cascade="all, delete-orphan")

class RepairPhoto(Base):
    __tablename__ = "repair_photos"
    id = Column(Integer, primary_key=True, index=True)
    repair_order_id = Column(Integer, ForeignKey("repair_orders.id"), nullable=False)
    photo_url = Column(String(500), nullable=False)
    photo_type = Column(String(20), default="scene")
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default=func.now())
    repair_order = relationship("RepairOrder", back_populates="photos")
    uploader = relationship("User")

class RepairStatusHistory(Base):
    __tablename__ = "repair_status_history"
    id = Column(Integer, primary_key=True, index=True)
    repair_order_id = Column(Integer, ForeignKey("repair_orders.id"), nullable=False)
    old_status = Column(Enum(RepairStatus))
    new_status = Column(Enum(RepairStatus), nullable=False)
    operator_id = Column(Integer, ForeignKey("users.id"))
    remark = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
    repair_order = relationship("RepairOrder", back_populates="status_history")
    operator = relationship("User")

class RepairMaterial(Base):
    __tablename__ = "repair_materials"
    id = Column(Integer, primary_key=True, index=True)
    repair_order_id = Column(Integer, ForeignKey("repair_orders.id"), nullable=False)
    material_name = Column(String(100), nullable=False)
    quantity = Column(Integer, default=1)
    unit_price = Column(DECIMAL(10, 2), default=0)
    total_price = Column(DECIMAL(10, 2), default=0)
    remark = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    repair_order = relationship("RepairOrder", back_populates="materials")

class RepairLabor(Base):
    __tablename__ = "repair_labors"
    id = Column(Integer, primary_key=True, index=True)
    repair_order_id = Column(Integer, ForeignKey("repair_orders.id"), nullable=False)
    worker_name = Column(String(50), nullable=False)
    work_type = Column(String(50))
    work_hours = Column(DECIMAL(5, 2), default=0)
    hourly_rate = Column(DECIMAL(10, 2), default=0)
    total_price = Column(DECIMAL(10, 2), default=0)
    remark = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    repair_order = relationship("RepairOrder", back_populates="labors")

class Announcement(Base):
    __tablename__ = "announcements"
    id = Column(Integer, primary_key=True, index=True)
    community_id = Column(Integer, ForeignKey("communities.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    is_top = Column(Boolean, default=False)
    view_count = Column(Integer, default=0)
    publish_at = Column(DateTime)
    expire_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    community = relationship("Community")

class Visitor(Base):
    __tablename__ = "visitors"
    id = Column(Integer, primary_key=True, index=True)
    community_id = Column(Integer, ForeignKey("communities.id"), nullable=False)
    house_id = Column(Integer, ForeignKey("houses.id"), nullable=False)
    visitor_name = Column(String(50), nullable=False)
    visitor_phone = Column(String(20))
    visitor_id_card = Column(String(30))
    visit_date = Column(DateTime, nullable=False)
    visit_purpose = Column(String(100))
    status = Column(Enum(VisitorStatus), default=VisitorStatus.PENDING)
    checked_in_at = Column(DateTime)
    checked_out_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    community = relationship("Community")
    house = relationship("House")
