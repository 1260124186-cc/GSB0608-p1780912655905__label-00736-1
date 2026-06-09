# ---- Stage 1: Build ----
FROM node:20-slim AS builder

# node:20-slim 同时支持 linux/amd64 和 linux/arm64

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install --registry=https://registry.npmmirror.com

COPY . .
RUN npm run build

# ---- Stage 2: Serve ----
FROM nginx:1.25-alpine AS runtime

# nginx:1.25-alpine 同时支持 linux/amd64 和 linux/arm64

# 移除默认配置
RUN rm /etc/nginx/conf.d/default.conf

# 复制自定义 nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 从构建阶段复制产物
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
