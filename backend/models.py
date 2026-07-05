from datetime import date

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(15))

    role = db.Column(db.String(20), nullable=False)          # admin, staff, trekker
    status = db.Column(db.String(20), default="Active")      # Active, Blacklisted
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)

    # Applicable only for staff
    experience = db.Column(db.Integer)
    specialization = db.Column(db.String(100))

    bookings = db.relationship(
        "Booking",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    trek_assignments = db.relationship(
        "TrekStaff",
        back_populates="staff",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User {self.name} ({self.role})>"


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    max_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)

    image_url = db.Column(db.String(255))

    status = db.Column(db.String(20), default="Pending")
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)

    bookings = db.relationship(
        "Booking",
        back_populates="trek",
        cascade="all, delete-orphan"
    )

    staff_assignments = db.relationship(
        "TrekStaff",
        back_populates="trek",
        cascade="all, delete-orphan"
    )

    @property
    def duration(self):
        return (self.end_date - self.start_date).days

    def __repr__(self):
        return f"<Trek {self.name}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "trek_id",
            name="unique_booking"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)

    booking_date = db.Column(db.Date, default=date.today)

    status = db.Column(db.String(20), default="Booked")
    payment_status = db.Column(db.String(20), default="Pending")

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False
    )

    user = db.relationship(
        "User",
        back_populates="bookings"
    )

    trek = db.relationship(
        "Trek",
        back_populates="bookings"
    )

    def __repr__(self):
        return f"<Booking {self.id}>"


class TrekStaff(db.Model):
    __tablename__ = "trek_staff"

    __table_args__ = (
        db.UniqueConstraint(
            "trek_id",
            "staff_id",
            name="unique_staff_assignment"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False
    )

    staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    trek = db.relationship(
        "Trek",
        back_populates="staff_assignments"
    )

    staff = db.relationship(
        "User",
        back_populates="trek_assignments"
    )

    def __repr__(self):
        return f"<TrekStaff Trek:{self.trek_id} Staff:{self.staff_id}>"