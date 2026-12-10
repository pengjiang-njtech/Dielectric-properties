# Dielectric Database v1.0

静态介电常数查询软件，使用本地 SQLite 数据库；不包含复介电实部、虚部或频率字段。

## GitHub + Streamlit Cloud 部署

1. 将本文件夹的**内容**上传到一个新的 GitHub 仓库根目录。
2. 在 Streamlit Community Cloud 中选择该仓库。
3. Main file path 填写 `streamlit_app.py`。
4. 点击 Deploy。

部署所需的数据库已位于 `data/dielectric_static_only.db`，无需环境变量、API key 或额外下载。
