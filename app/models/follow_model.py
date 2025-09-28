from sqlalchemy import Column, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base


class Follow(Base):
    __tablename__ = "follows"

    follower_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    followee_id = Column(Integer, ForeignKey("users.id"), primary_key=True)

    follower = relationship(
        "User", foreign_keys=[follower_id], back_populates="following"
    )
    followee = relationship(
        "User", foreign_keys=[followee_id], back_populates="followers"
    )

    __table_args__ = (
        UniqueConstraint("follower_id", "followee_id", name="_follower_followee_uc"),
    )
