# ---- Build & Run ----
FROM python:3.11-slim

# 跨平台基础镜像 python:3.11-slim 同时支持 linux/amd64 和 linux/arm64
# 验证: docker pull --platform linux/arm64 python:3.11-slim

WORKDIR /app

# 系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc default-libmysqlclient-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 先复制依赖清单，利用 Docker 缓存
COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

# 复制项目代码
COPY . .

# 创建日志目录
RUN mkdir -p /app/logs

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
