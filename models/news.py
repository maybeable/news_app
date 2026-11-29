from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime

class Base(DeclarativeBase):
    pass

class Category(Base):

    __tablename__ = "news_category"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="新闻分类ID")
    name: Mapped[str] = mapped_column(String(50),unique=True, nullable=False, comment="新闻分类名称")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="新闻分类排序")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name={self.name}, sort_order={self.sort_order})>"