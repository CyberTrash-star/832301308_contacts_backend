"""联系人管理API控制器"""
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError

from exts import db
from models import UserModel

# 创建蓝图
bp = Blueprint('contacts', __name__)


@bp.route('/users', methods=['GET'])
def get_users():
    """
    获取联系人列表（支持搜索）

    查询参数:
        keyword: 搜索关键词，用于匹配姓名或电话号码

    返回:
        JSON响应，包含联系人列表
    """
    keyword = request.args.get('keyword', '').strip()
    query = UserModel.query

    if keyword:
        query = query.filter(
            (UserModel.username.like(f"%{keyword}%")) |
            (UserModel.phone_number.like(f"%{keyword}%"))
        )

    users = query.all()
    return jsonify({
        'code': 200,
        'message': 'success',
        'data': [user.to_dict() for user in users]
    })


@bp.route('/users', methods=['POST'])
def add_user():
    """
    添加新联系人

    请求体:
        JSON对象，包含username, phone_number, address字段

    返回:
        JSON响应，包含添加结果和新创建的联系人信息
    """
    data = request.get_json() or {}

    # 验证必要字段
    required_fields = ['username', 'phone_number', 'address']
    for field in required_fields:
        if field not in data or not data[field].strip():
            return jsonify({
                'code': 400,
                'message': f'缺少必要参数: {field}'
            }), 400

    try:
        user = UserModel(
            username=data['username'].strip(),
            phone_number=data['phone_number'].strip(),
            address=data['address'].strip()
        )
        db.session.add(user)
        db.session.commit()

        return jsonify({
            'code': 201,
            'message': '添加成功',
            'data': user.to_dict()
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'code': 400,
            'message': '电话号码已存在'
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': f'服务器错误: {str(e)}'
        }), 500


@bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """
    获取单个联系人详情

    参数:
        user_id: 联系人ID

    返回:
        JSON响应，包含联系人详情
    """
    user = UserModel.query.get(user_id)
    if not user:
        return jsonify({
            'code': 404,
            'message': '联系人不存在'
        }), 404

    return jsonify({
        'code': 200,
        'message': 'success',
        'data': user.to_dict()
    })


@bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """
    更新联系人信息

    参数:
        user_id: 联系人ID

    请求体:
        JSON对象，包含需要更新的字段（username, phone_number, address）

    返回:
        JSON响应，包含更新结果和更新后的联系人信息
    """
    user = UserModel.query.get(user_id)
    if not user:
        return jsonify({
            'code': 404,
            'message': '联系人不存在'
        }), 404

    data = request.get_json() or {}

    # 更新字段（只更新提供的字段）
    if 'username' in data:
        user.username = data['username'].strip()
    if 'phone_number' in data:
        user.phone_number = data['phone_number'].strip()
    if 'address' in data:
        user.address = data['address'].strip()

    try:
        db.session.commit()
        return jsonify({
            'code': 200,
            'message': '修改成功',
            'data': user.to_dict()
        })
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            'code': 400,
            'message': '电话号码已存在'
        }), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': f'服务器错误: {str(e)}'
        }), 500


@bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """
    删除联系人

    参数:
        user_id: 联系人ID

    返回:
        JSON响应，包含删除结果
    """
    user = UserModel.query.get(user_id)
    if not user:
        return jsonify({
            'code': 404,
            'message': '联系人不存在'
        }), 404

    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({
            'code': 200,
            'message': '删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': f'删除失败: {str(e)}'
        }), 500