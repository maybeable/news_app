from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    所有 ORM 模型的公共基类。
    全项目只能有这一个 Base：继承者共用同一份 registry 与 metadata，
    外键（如 ForeignKey("user.id")）和 relationship 才能互相解析到。
    """
    pass
