"""数据模型定义"""
from datetime import datetime

from exts import db


class UserModel(db.Model):
    """联系人模型"""
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(100), nullable=False, comment='联系人姓名')
    phone_number = db.Column(
        db.String(20),
        nullable=False,
        unique=True,
        comment='联系电话'
    )
    address = db.Column(db.String(200), nullable=False, comment='联系地址')
    join_time = db.Column(
        db.DateTime,
        default=datetime.now,
        comment='创建时间'
    )

    def to_dict(self):
        """将模型实例转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'phone_number': self.phone_number,
            'address': self.address,
            'join_time': self.join_time.strftime('%Y-%m-%d %H:%M:%S')
        }