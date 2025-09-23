# Order Insight

## Introduction

[Try the demo site](http://3.26.150.220/)

### Problem

1. 企業營運產生大量 PDF 訂單
2. 效率低落
   人工掃視這些文件，無法在雜亂中獲得商業營運的見解

### Solution: Extract insights from unstructured data

![Architecture](./demo-images/architecture.png)

1. 使用者上傳 PDF
2. Order Insight 解析並結構化 PDF
   1. JSON 傳回給使用者
   2. 資料依照設計好的 schema 存入 PostgreSQL
3. Order Insight 計算結果，透過 FastAPI 開放 API 給前端 (Streamlit)
4. Streamlit 負責展示 dashboard，提供商業營運的見解

## Demo

### Basic Information

從使用者上傳的 PDF，即時統計以下關鍵指標：

- 訂單總數
- 銷售的產品類別數（Unique）
- 顧客數（Unique）
- 出貨國家數（Unique）
- 出貨地區數（Unique）

![Basic info](./demo-images/basic-info.png)

## **Revenue Information**

系統會針對營收資料進行即時統計，包括：

1. 訂單總營收
2. 平均單筆訂單金額

此外，為了協助分析與辨識高價值客群與市場，系統提供三種彙總選項，可依以下維度進行統計：

- **Per Region**：各地區營收分布
- **Per Country**：各國家營收分布
- **Per Customer Name**：各顧客營收貢獻

![Rev info](./demo-images/rev-info.png)

## **Operational Efficiency**

為了協助企業從 Shipping Order 中找出營運效率可改善的環節，特別針對**出貨延遲時間**進行統計分析：

- Per Shipper：哪個出貨商的平均延遲時間最長？
- Per Employee：哪位員工處理的訂單延遲時間最久？

透過這些指標，能更精確地識別營運瓶頸，並制定改善策略以提升整體物流效率

![Op Info](./demo-images/op-info.png)

# Project Structure

```sql
order-insight/
├── app/
│   ├── __init__.py
│   ├── crud/
│   │   ├── __init__.py
│   │   └── orders.py       # DB operation
│   ├── db.py               # DB 連線、建表
│   ├── extractor.py        # PDF parser
│   ├── main.py             # FastAPI 入口
│   └── models.py           # Pydantic schema
│
├── dashboards/
│   ├── Order_Upload.py     # PDF 上傳 UI
│   └── pages/
│       └── 1_Metrics.py    # 營運指標計算
│
├── data/                   # 存放使用者上傳的 PDF
├── Dockerfile
└── README.md
```

## Features

| **模組**   | **功能說明**                             | **技術**            |
| ---------- | ---------------------------------------- | ------------------- |
| 資料上傳   | 上傳 PDF，觸發抽取與入庫                 | Streamlit / FastAPI |
| 結構化儲存 | 存入 DB（Postgres）                      | SQLAlchemy          |
| 資料視覺化 | 顯示營運資訊、計算指標                   | Streamlit / Pandas  |
| 資料 API   | 開放 /orders、/uploadfile 給其他系統串接 | FastAPI             |
| 資料驗證   | 驗證欄位正確性、避免資料污染             | Pydantic            |

## How to run it ?

```sql
# Rename .env.example to .env and fill in the information
DATABASE_URL=postgresql+psycopg2://<POSTGRES_USER>:<POSTGRES_PASSWORD>@<POSTGRES_HOST>:<POSTGRES_PORT>/<POSTGRES_DB>
POSTGRES_USER=<your_postgres_user>
POSTGRES_PASSWORD=<your_postgres_password>
POSTGRES_DB=<your_postgres_db>

# Create environment
python -m venv venv
source venv/bin/activate

# Install packages
pip install -r requirements.txt

docker compose build

docker compose up
```

- 伺服器會在 http://127.0.0.1:8000 啟動
- 你可以打開 http://127.0.0.1:8000/docs 查看 API 文件 (Swagger UI)
- 預設會在 http://127.0.0.1:8501 啟動 dashboard
