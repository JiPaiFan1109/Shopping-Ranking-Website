# 运行与维护

[项目介绍](../README.md) · [测试](../tests/test_goodbuy.py)

## 数据

- 演示模式和普通模式分别使用 `instance/demo.sqlite`、`instance/goodbuy.sqlite`。启动时创建缺失的表，已有数据保留。演示模式会允许直接进入样例身份，只应在本机使用。
- 新商品照片保存在 `instance/products`，上传请求上限为 8 MiB，解码尺寸上限为 1600 万像素。照片按比例缩小至最长边 1400 像素以内，重新编码为 WebP。备份数据库时一并备份照片目录。
- 旧项目的 `data.sqlite` 不会被自动打开。旧版使用 `Users`、`UploadProducts` 和 `Comments` 等表，这次把评分放入独立的 `Ratings` 表。旧评论保留为文字，不推断星级。历史数据库迁移前需单独核对字段和文件路径。
- 本地开发未指定 `SECRET_KEY` 时，每次启动都会生成新密钥，旧登录状态会失效。`FLASK_CONFIG=production` 要求提供稳定的随机密钥，并启用 HTTPS Cookie。请使用专门的 WSGI 服务器。演示账号不应用于公网。
- `instance/GoodBuy.log` 记录注册、登录、上架和评价等事件。单文件达到 1,000,000 字节时轮转，保留 3 份备份。应用日志不记录密码或评论正文。

## 验证

`python -m pytest -q` 使用独立数据库和临时目录，覆盖空库启动、样例重复初始化、排名与筛选、角色隔离、签名表单、输入校验、评论与评分分离、图片解码及新文件访问。浏览器截图来自内置示例。生产部署、历史数据库迁移和高并发写入未做验证。

## 开源组件与素材

| 组件 | 许可 | 在本项目中的用途 |
| --- | --- | --- |
| [Flask](https://github.com/pallets/flask) / [Flask-SQLAlchemy](https://github.com/pallets-eco/flask-sqlalchemy) | BSD-3-Clause | 沿用应用工厂和蓝图，更新查询与分页接口 |
| [SQLAlchemy](https://github.com/sqlalchemy/sqlalchemy) | MIT | 聚合子查询、联合主键和事务 |
| [Flask-WTF](https://github.com/pallets-eco/flask-wtf) / [WTForms](https://github.com/pallets-eco/wtforms) | BSD-3-Clause | 表单校验和 CSRF 防护 |
| [Pillow](https://github.com/python-pillow/Pillow) | MIT-CMU | 照片校验和缩放 |
| [Lucide 0.468.0](https://github.com/lucide-icons/lucide) | [ISC，含 Feather 的 MIT 声明](../app/static/lucide/LICENSE) | 按需打包本地 SVG，无需图标 CDN |
| [pytest](https://github.com/pytest-dev/pytest) / [Ruff](https://github.com/astral-sh/ruff) | MIT | 开发测试和格式检查 |

[商品示例图](../app/static/demo/catalog.png) 是为本项目生成的 AI 演示素材，六件商品使用同一张精灵图。图片、评分和文案都不代表真实商家或消费者。
