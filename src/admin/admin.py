from sqladmin import ModelView

from src.models import User


class UserAdmin(ModelView, model=User):
    icon = "fa-solid fa-user"
    column_list = [
        User.id,
        User.email,
        User.first_name,
        User.last_name,
        User.username,
        User.uuid,
        User.user_image,
        User.company,
        User.mobile_number,
        User.type,
        User.is_deleted,
        User.created_at,
    ]


admin_models = [UserAdmin]
