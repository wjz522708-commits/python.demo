""" 霸王茶姬销量数据分析可视化平台 - Flask 后端 """
# 导入csv模块，用于读取csv数据文件
import csv
# 导入os模块，用于路径相关操作
import os
# 导入sqlite3模块，用于操作SQLite数据库
import sqlite3
# 从flask包导入Flask核心类、jsonify（返回json）、send_from_directory（返回静态文件）
from flask import Flask, jsonify, send_from_directory

# 实例化Flask应用，指定静态资源文件夹为../frontend，静态访问路径为空
app = Flask(__name__, static_folder="../frontend", static_url_path="")

# 定义csv数据文件路径，__file__是当前脚本路径，拼接得到data下的csv文件
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "bawangchaji_sales.csv")
# 定义sqlite数据库文件路径，放在当前脚本同级目录
DB_PATH = os.path.join(os.path.dirname(__file__), "bawangchaji.db")


def init_db():
    """读取 CSV 并写入 SQLite"""
    # 连接sqlite数据库，不存在则自动创建
    conn = sqlite3.connect(DB_PATH)
    # 获取数据库游标，用于执行sql语句
    cur = conn.cursor()
    # 如果sales表已存在，先删除
    cur.execute("DROP TABLE IF EXISTS sales")
    # 创建sales销售数据表，定义各个字段类型
    cur.execute(
        """CREATE TABLE sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, city TEXT, store_id TEXT, product TEXT,
            category TEXT, unit_price REAL, quantity INTEGER,
            discount REAL, revenue REAL, member_pct REAL,
            weather TEXT, season TEXT, is_holiday TEXT, campaign TEXT
        )"""
    )
    # 打开csv文件，utf-8编码读取
    with open(DATA_PATH, encoding="utf-8") as f:
        # 使用DictReader按字典形式读取csv，表头作为key
        reader = csv.DictReader(f)
        # 循环遍历csv每一行数据
        for row in reader:
            # 执行插入语句，将一行数据写入sales表
            cur.execute(
                "INSERT INTO sales VALUES (NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    row["日期"], row["城市"], row["门店编号"], row["产品名称"],
                    row["产品类别"], float(row["单价(元)"]), int(row["销量(杯)"]),
                    float(row["折扣"]), float(row["实付金额(元)"]),
                    float(row["会员占比(%)"]), row["天气"], row["季节"],
                    row["是否节假日"], row["营销活动"],
                ),
            )
    # 提交事务，保存数据库修改
    conn.commit()
    # 关闭数据库连接
    conn.close()


def query(sql, params=()):
    """通用查询函数，执行sql并返回字典列表"""
    # 连接数据库
    conn = sqlite3.connect(DB_PATH)
    # 设置row_factory，让查询结果可以按字段名取值
    conn.row_factory = sqlite3.Row
    # 执行sql，传入参数，获取全部查询结果
    rows = conn.execute(sql, params).fetchall()
    # 关闭数据库连接
    conn.close()
    # 将sqlite行对象转为字典，组成列表返回
    return [dict(r) for r in rows]


# ── 前端路由 ──────────────────────────────────────────
# 根路径路由，访问首页
@app.route("/")
def index():
    # 返回静态文件夹里的index.html前端页面
    return send_from_directory(app.static_folder, "index.html")


# ── API ───────────────────────────────────────────────
# 总览KPI接口，统计总销量、总营收、记录数、平均会员占比
@app.route("/api/summary")
def api_summary():
    """总览 KPI"""
    # 执行聚合查询，拿到汇总指标
    r = query("SELECT SUM(quantity) as total_qty, SUM(revenue) as total_revenue, COUNT(*) as total_records, AVG(member_pct) as avg_member FROM sales")[0]
    # 将结果以json格式返回给前端
    return jsonify(r)

# 月度销量趋势接口，按年月分组统计销量和营收
@app.route("/api/monthly")
def api_monthly():
    """月度销量趋势"""
    # 按年月分组，统计销量、营收，按时间升序排序
    rows = query("SELECT strftime('%Y-%m', date) as month, SUM(quantity) as qty, SUM(revenue) as revenue FROM sales GROUP BY month ORDER BY month")
    # 返回json数据
    return jsonify(rows)

# 产品销量排名接口，按产品分组统计销量、营收，按销量降序
@app.route("/api/product_rank")
def api_product_rank():
    """产品销量排名"""
    rows = query("SELECT product, category, SUM(quantity) as qty, SUM(revenue) as revenue FROM sales GROUP BY product ORDER BY qty DESC")
    return jsonify(rows)

# 城市销量排名接口，按城市分组，按营收降序
@app.route("/api/city_rank")
def api_city_rank():
    """城市销量排名"""
    rows = query("SELECT city, SUM(quantity) as qty, SUM(revenue) as revenue FROM sales GROUP BY city ORDER BY revenue DESC")
    return jsonify(rows)

# 季节对比接口，按季节分组统计销量、营收
@app.route("/api/season")
def api_season():
    """季节对比"""
    rows = query("SELECT season, SUM(quantity) as qty, SUM(revenue) as revenue FROM sales GROUP BY season")
    return jsonify(rows)

# 产品类别饼图接口，按类别统计销量
@app.route("/api/category_pie")
def api_category_pie():
    """产品类别占比"""
    rows = query("SELECT category, SUM(quantity) as qty FROM sales GROUP BY category ORDER BY qty DESC")
    return jsonify(rows)

# 天气影响分析接口，按天气分组，统计平均销量、总销量
@app.route("/api/weather")
def api_weather():
    """天气影响"""
    rows = query("SELECT weather, AVG(quantity) as avg_qty, SUM(quantity) as total_qty FROM sales GROUP BY weather ORDER BY total_qty DESC")
    return jsonify(rows)

# 营销活动效果接口，空活动统一命名为“无活动”，统计平均销量、营收、天数
@app.route("/api/campaign")
def api_campaign():
    """营销活动效果"""
    rows = query("SELECT CASE WHEN campaign IS NOT NULL AND campaign != '' THEN campaign ELSE '无活动' END as campaign, AVG(quantity) as avg_qty, SUM(revenue) as revenue, COUNT(*) as days FROM sales GROUP BY campaign ORDER BY revenue DESC")
    return jsonify(rows)

# 节假日对比接口，区分节假日/非节假日，统计平均销量、平均营收
@app.route("/api/holiday")
def api_holiday():
    """节假日对比"""
    rows = query("SELECT is_holiday, AVG(quantity) as avg_qty, AVG(revenue) as avg_revenue FROM sales GROUP BY is_holiday")
    return jsonify(rows)

# 折扣分析接口，按折扣分组，统计平均销量、营收
@app.route("/api/discount")
def api_discount():
    """折扣分析"""
    rows = query("SELECT discount, AVG(quantity) as avg_qty, SUM(revenue) as revenue FROM sales GROUP BY discount ORDER BY discount")
    return jsonify(rows)

# 城市-产品热力图接口，统计每个城市每个产品的销量
@app.route("/api/city_product")
def api_city_product():
    """城市 x 产品 热力图"""
    # 分组查询城市、产品、销量
    rows = query("SELECT city, product, SUM(quantity) as qty FROM sales GROUP BY city, product")
    # 提取所有城市并排序
    cities = sorted(set(r["city"] for r in rows))
    # 提取所有产品并排序
    products = sorted(set(r["product"] for r in rows))
    # 组装成 [产品下标,城市下标,销量] 格式，适配echarts热力图
    data = [[products.index(r["product"]), cities.index(r["city"]), r["qty"]] for r in rows]
    # 返回城市列表、产品列表、热力图数据
    return jsonify({"cities": cities, "products": products, "data": data})

# 程序入口，直接运行该脚本时启动服务
if __name__ == "__main__":
    # 如果数据库文件不存在，则初始化数据库，导入csv数据
    if not os.path.exists(DB_PATH):
        init_db()
    # 启动flask服务，监听所有网卡，端口8080，开启调试模式
    app.run(host="0.0.0.0", port=8080, debug=True)
 