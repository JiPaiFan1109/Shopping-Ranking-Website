from decimal import Decimal, InvalidOperation

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import (
    DecimalField,
    PasswordField,
    RadioField,
    StringField,
    TextAreaField,
    ValidationError,
)
from wtforms.validators import (
    DataRequired,
    EqualTo,
    InputRequired,
    Length,
    Optional,
    Regexp,
)


def trim(value):
    return value.strip() if value else value


class LoginForm(FlaskForm):
    username = StringField(
        "用户名", filters=[trim], validators=[DataRequired(), Length(max=64)]
    )
    password = PasswordField("密码", validators=[DataRequired(), Length(max=128)])


class RegistrationForm(LoginForm):
    username = StringField(
        "用户名",
        filters=[trim],
        validators=[
            DataRequired(),
            Length(min=3, max=32, message="用户名应为 3 至 32 个字符。"),
            Regexp(
                r"^[\w.-]+$", message="用户名仅支持文字、数字、点、短横线和下划线。"
            ),
        ],
    )
    password = PasswordField(
        "密码",
        validators=[
            DataRequired(),
            Length(min=8, max=128, message="密码应为 8 至 128 个字符。"),
        ],
    )
    password2 = PasswordField(
        "确认密码",
        validators=[DataRequired(), EqualTo("password", message="两次密码不一致。")],
    )


class ProductForm(FlaskForm):
    productPhoto = FileField(
        "商品照片",
        validators=[
            FileRequired(message="请选择一张商品照片。"),
            FileAllowed(
                ["png", "jpg", "jpeg", "webp"],
                message="请上传 PNG、JPEG 或 WebP 图片。",
            ),
        ],
    )
    productName = StringField(
        "商品名称",
        filters=[trim],
        validators=[DataRequired(), Length(max=64, message="商品名称最长 64 个字。")],
    )
    price = DecimalField("价格（元）", places=2, validators=[InputRequired()])
    description = TextAreaField(
        "商品介绍",
        filters=[trim],
        validators=[DataRequired(), Length(max=1200, message="介绍最长 1200 个字。")],
    )

    def validate_price(self, field):
        value = field.data
        try:
            if (
                value is None
                or not value.is_finite()
                or not Decimal("0.01") <= value <= Decimal("99999999.99")
                or value != value.quantize(Decimal("0.01"))
            ):
                raise ValidationError("请填写有效的正数价格，最多保留两位小数。")
        except InvalidOperation:
            raise ValidationError("请输入正确的金额。") from None


class CommentForm(FlaskForm):
    stars = RadioField(
        "评分", choices=[str(n) for n in range(1, 6)], validators=[Optional()]
    )
    body = TextAreaField(
        "评价",
        filters=[trim],
        validators=[Optional(), Length(max=1000, message="评价最长 1000 个字。")],
    )
