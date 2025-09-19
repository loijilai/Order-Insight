#!/bin/bash
# 檔名：rebuild.sh

BACKEND_IMAGE_NAME="order-insight/backend"
BACKEND_CONTAINER_NAME="backend-test"
DASHBOARD_IMAGE_NAME="order-insight/dashboards"
DASHBOARD_CONTAINER_NAME="dashboards-test"

# 1. 重新 build image
docker pull postgres
docker build -t $BACKEND_IMAGE_NAME -f Dockerfile.backend .
docker build -t $DASHBOARD_IMAGE_NAME -f Dockerfile.dashboards .

# 2. 如果舊容器存在就刪掉
docker rm -f "some-postgres" 2>/dev/null
docker rm -f $BACKEND_CONTAINER_NAME 2>/dev/null
docker rm -f $DASHBOARD_CONTAINER_NAME 2>/dev/null

# 3. 啟動新容器
docker network create order-net
docker run -d --name $BACKEND_CONTAINER_NAME --network order-net -p 8000:80 $BACKEND_IMAGE_NAME
docker run -d --name $DASHBOARD_CONTAINER_NAME --network order-net -p 8501:8501 $DASHBOARD_IMAGE_NAME
docker run \
    --name some-postgres \
    -e POSTGRES_USER="loijilai" \
    -e POSTGRES_DB="order_insight_db" \
    -e POSTGRES_PASSWORD=abc123 \
    -p 5431:5432 \
    --network order-net \
    -d postgres

