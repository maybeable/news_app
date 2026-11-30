from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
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

class News(Base):

    __tablename__ = "news"

    __table_args__ = (
        Index("fk_category_idX", "category_id"),
        Index("idx_publish_time", "publish_time"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="新闻ID")
    title:Mapped[str] = mapped_column(String(255), nullable=False, comment="新闻标题")
    description:Mapped[Optional[str]] = mapped_column(String(500), comment="新闻简介")
    content:Mapped[str] = mapped_column(Text, nullable=False, comment="新闻内容")
    image:Mapped[Optional[str]] = mapped_column(String(255), comment="新闻图片封面URL")
    author:Mapped[Optional[str]] = mapped_column(String(50), comment="新闻作者")
    category_id:Mapped[int] = mapped_column(Integer, ForeignKey("news_category.id"), nullable=False, comment="新闻分类ID")
    views:Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="新闻浏览量")
    publish_time:Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="新闻发布时间")
    created_at:Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at:Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def __repr__(self) -> str:
            return f"<News(id={self.id}, title={self.title}, views={self.views}, publish_time={self.publish_time})>"