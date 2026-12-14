# HIS 药品管理系统 💊🏥

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/) [![FastAPI](https://img.shields.io/badge/FastAPI-green)](https://fastapi.tiangolo.com/) [![Vue 3](https://img.shields.io/badge/Vue-3-brightgreen)](https://vuejs.org/) [![Element Plus](https://img.shields.io/badge/Element-Plus-blue)](https://element-plus.org/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

> **语言 / Language**：[中文](README.md) · [English](README.en.md)

面向医院药库与药房场景的药品管理系统，覆盖药品字典、供应商资质、采购入库、批次库存、请领调拨、库存盘点与智能预警全流程。前后端分离架构，后端 FastAPI 提供 REST API，前端 Vue 3 + Element Plus 构建管理界面，MySQL 存储业务数据。

> **📚 项目说明**：这是一个课程实战项目，按照软件需求规格说明书（SRS）分阶段迭代开发：阶段 1 完成基础档案与用户体系，阶段 2 完成批次库存核心，阶段 3 完成采购域与出入库单据，阶段 4 完成请领调拨、盘点与预警。代码中保留了各阶段的设计注释，便于对照学习业务落地过程。

## 🎬 演示截图

以下截图来自**本地实际运行**（测试数据，无真实患者信息），由 [`frontend9.15/frontend/scripts/capture_screenshots.mjs`](frontend9.15/frontend/scripts/capture_screenshots.mjs) 自动生成，页面数据均来自真实后端接口（非 mock）。按业务模块分组：

### 登录与工作台

| 登录页 | 工作台（预警 + 快捷入口） |
|:---:|:---:|
| <img src="docs/screenshots/01-login.png" alt="登录" width="420"> | <img src="docs/screenshots/02-dashboard.png" alt="工作台" width="420"> |

### 药品与基础档案

| 药品字典 | 药品分类 |
|:---:|:---:|
| <img src="docs/screenshots/03-drug-list.png" alt="药品字典" width="420"> | <img src="docs/screenshots/04-categories.png" alt="药品分类" width="420"> |

| 库房档案 | 供应商管理 |
|:---:|:---:|
| <img src="docs/screenshots/05-warehouses.png" alt="库房档案" width="420"> | <img src="docs/screenshots/06-suppliers.png" alt="供应商" width="420"> |

### 采购管理

| 采购计划 | 采购订单 | 验收入库 |
|:---:|:---:|:---:|
| <img src="docs/screenshots/07-purchase-plan.png" alt="采购计划" width="300"> | <img src="docs/screenshots/08-purchase-orders.png" alt="采购订单" width="300"> | <img src="docs/screenshots/09-inbound.png" alt="验收入库" width="300"> |

### 库存管理

| 批次库存 | 库存预警 | 请领调拨 |
|:---:|:---:|:---:|
| <img src="docs/screenshots/10-batches.png" alt="批次库存" width="300"> | <img src="docs/screenshots/11-alerts.png" alt="库存预警" width="300"> | <img src="docs/screenshots/12-applies.png" alt="请领调拨" width="300"> |

### 系统管理

| 用户管理 |
|:---:|
| <img src="docs/screenshots/13-users.png" alt="用户管理" width="680"> |

## ✨ 功能特点

- **药品字典管理**：通用名、商品名、剂型、规格、批准文号、医保编码、基药/集采/高警示/冷藏、麻精毒放特殊管理标志等全字段维护
- **树形药品分类**：parent_id 自引用的多级分类，药品与分类多对多关联
- **批次库存管理**：以「药品 + 库房 + 批号 + 有效期」为最小库存单元，联合唯一键保证账实清晰
- **FEFO 智能出库**：默认近效期优先（First Expired First Out），可配置切换 FIFO；过期批次自动拦截、禁止出库仅可报损
- **六类预警引擎**：库存缺货、库存下限、库存上限、近效期、临期、过期预警，按红/橙/黄/蓝分级并给出处理建议
- **采购全流程**：采购建议自动测算 → 采购订单状态机与审批 → 验收入库 → 采购退货，支持部分到货与在途数量管理
- **请领调拨**：药房在线请领、药库审核出库、药房确认接收，在途超期自动作废并回滚库存
- **库存盘点**：创建盘点单时锁定账面快照，盘点期间锁定库房禁止出入库，盘盈盘亏差异走审批流程
- **供应商管理**：供应商档案与营业执照、药品经营许可证、GSP 证书等资质有效期管理
- **权限与安全**：JWT 令牌登录、图形验证码、6 种角色 RBAC 权限控制、前端菜单级路由守卫
- **审计日志**：登录、新增、修改、删除、审批等关键操作全程留痕，日志只增不改
- **工作台仪表盘**：预警汇总与业务概览一屏掌握

## 🏗️ 项目结构

```
HIS_drug_project/
├── his_drug.sql                          # 数据库脚本（21 张表 + 初始账号与业务数据）
├── .gitignore
├── README.md / README.en.md              # 本文档（中文 / 英文）
├── docs/screenshots/                     # README 演示截图（13 张，真实运行）
├── drug_backend9.15 new/                 # 后端工程
│   └── drug_backend/
│       ├── main.py                       # FastAPI 入口（路由注册、CORS、全局异常处理）
│       ├── deps.py                       # 依赖注入（登录校验、角色权限控制）
│       ├── security_biz.py               # JWT 签发解析、PBKDF2 密码哈希、密码复杂度校验
│       ├── check_user.py                 # 数据库表与行数检查脚本
│       ├── utils.py                      # 统一响应封装、业务异常 BizError
│       ├── requirements.txt              # Python 依赖
│       ├── test_main.http                # 接口测试文件
│       ├── ApiService/                   # API 路由层
│       │   ├── auth.py                   # 认证（验证码/登录/登出/改密）
│       │   ├── usersApi.py               # 用户管理
│       │   ├── warehousesApi.py          # 库房档案
│       │   ├── categories.py             # 药品分类
│       │   ├── drugsApi.py               # 药品字典
│       │   ├── suppliersApi.py           # 供应商
│       │   ├── batches.py                # 批次库存
│       │   ├── inventory_batchesApi.py   # 批次库存查询
│       │   ├── transactions.py           # 库存流水
│       │   ├── alerts.py                 # 库存预警
│       │   ├── planApi.py                # 采购计划
│       │   ├── purchasePlanApi.py        # 采购建议
│       │   ├── inboundApi.py             # 验收入库
│       │   ├── returns.py                # 采购退货
│       │   ├── applies.py                # 请领调拨
│       │   └── stocktakes.py             # 库存盘点
│       ├── businessLogicModel/           # Pydantic 请求/响应模型
│       │   ├── businessModel.py
│       │   └── PurchaseModel.py
│       ├── config/                       # 配置模块
│       │   ├── database.py               # 数据库引擎与会话管理
│       │   └── globalConfig.py           # 全局配置（密钥、出库策略、审批阈值）
│       ├── models/                       # SQLAlchemy ORM 模型
│       │   └── models_drug.py            # 全部 21 张表对应的实体类
│       └── SysCore/                      # 核心领域服务
│           ├── inventory.py              # 库存变更唯一入口（入/出库、FEFO、过期同步）
│           ├── alerts.py                 # 六类预警计算引擎
│           ├── purchase_plan.py          # 采购建议量公式计算
│           └── captcha.py                # PIL 图形验证码
└── frontend9.15/                         # 前端工程
    └── frontend/
        ├── index.html
        ├── package.json                  # Node 依赖与脚本
        ├── vite.config.js                # Vite 配置（/api 代理到 8080）
        ├── package-lock.json
        └── src/
            ├── App.vue
            ├── main.js                   # 应用入口
            ├── layout/MainLayout.vue     # 侧边栏 + 顶栏主布局
            ├── router/index.js           # 路由表与全局守卫
            ├── stores/auth.js            # Pinia 登录态与权限
            ├── styles/theme.css          # 全局主题样式
            ├── utils/request.js          # Axios 封装（token 注入、统一错误处理）
            └── views/                    # 业务页面
                ├── Login.vue             # 登录
                ├── Dashboard.vue         # 工作台
                ├── base/Warehouses.vue   # 库房档案
                ├── drug/                 # 药品字典、分类、录入编辑
                ├── purchase/             # 供应商、采购计划/订单、入库、退货
                ├── inventory/            # 批次、流水、预警、请领调拨
                └── system/Users.vue      # 用户管理
```

## 🚀 快速开始

### 环境要求

- Python 3.10+（代码使用了 `X | None` 类型语法）
- Node.js 18+
- MySQL 5.7 / 8.0

### 1. 初始化数据库

登录 MySQL 后创建数据库并导入根目录下的脚本：

```sql
CREATE DATABASE his_drug DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE his_drug;
SOURCE D:/develop/HIS_drug_project/his_drug.sql;
```

也可以在 Navicat、MySQL Workbench 等工具中直接运行 `his_drug.sql`。

### 2. 修改数据库连接配置

默认连接配置位于后端两个文件中，请按本机 MySQL 账号修改：

- `drug_backend9.15 new/drug_backend/config/database.py`
- `drug_backend9.15 new/drug_backend/config/globalConfig.py`

```python
# 默认连接串（用户名 root，密码 123456，库名 his_drug）
mysql+mysqldb://root:123456@localhost:3306/his_drug
```

> Windows 上若 `mysqlclient`（即 `mysqldb` 驱动）安装失败，可执行 `pip install pymysql` 后将连接串前缀改为 `mysql+pymysql://`，其余部分不变。

### 3. 启动后端

```powershell
cd "drug_backend9.15 new/drug_backend"

# 创建并激活虚拟环境
python -m venv .venv
.venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt

# 启动服务（监听 127.0.0.1:8080）
python main.py
```

启动成功后访问 http://127.0.0.1:8080/ ，看到「HIS 药品管理系统 API 运行中」即正常。接口文档见 FastAPI 自动生成的 `/docs`。

### 4. 启动前端

```powershell
cd frontend9.15/frontend

# 安装依赖
npm install

# 启动开发服务器（监听 5173）
npm run dev
```

### 5. 访问应用

打开浏览器访问 http://localhost:5173 ，使用初始账号登录。

### 初始账号

数据库脚本内置 6 个角色账号，**统一初始密码为 `123456`**，建议登录后通过「修改密码」功能尽快更换：

| 账号 | 角色 | 说明 |
| --- | --- | --- |
| admin | 系统管理员 | 全部模块与用户管理权限 |
| wh_admin | 药库管理员 | 采购、入库、库存、调拨业务 |
| pha_out | 门诊药房药师 | 请领、药房库存查询 |
| pha_in | 住院药房药师 | 请领、药房库存查询 |
| director | 药学部主任 | 大额订单与盘点差异审批 |
| doctor | 临床医生 | 药品字典与库存查询 |

## 📖 使用指南

### 业务操作流程

1. **登录系统**：输入账号、密码与图形验证码，后端校验通过后签发 JWT，前端保存登录态并按角色加载菜单
2. **维护基础档案**：先在「库房档案」「药品分类」中建立库房与分类树，再录入药品字典与供应商资质
3. **制定采购计划**：系统依据近 90 天消耗、安全库存、在途量自动测算建议采购量，确认后生成采购订单
4. **订单审批与到货**：订单按「草稿 → 待审批 → 已批准 → 采购中 → 部分收货 → 已完成」流转，金额超阈值需药学部主任审批
5. **验收入库**：到货后录入批号、效期、追溯码，审核通过才正式增加批次库存并扣减在途
6. **日常库存管理**：通过批次库存、库存流水掌握账实，处理预警、请领调拨与采购退货
7. **定期盘点**：创建盘点单锁定账面，录入实盘数量，差异审批后自动盘盈入库/盘亏出库

### 核心业务规则

- **出库策略**：默认 FEFO 近效期优先（按有效期升序扣减），在 `globalConfig.py` 中改为 `FIFO` 可切换先进先出
- **过期拦截**：查询与出库前自动同步过期标志，过期药品禁止出库，仅可走报损流程
- **盘点锁定**：库房存在「盘点中/待审批」的盘点单时，禁止一切出入库操作
- **大额审批**：订单金额超过 10000 元（`AUDIT_APPROVE_THRESHOLD`）时审批人必须为药学部主任
- **请领在途**：药库出库后进入在途状态，超过 3 天药房未确认接收则单据自动作废、库存回滚
- **令牌有效期**：JWT 默认 2 小时过期，过期后需重新登录

## 🛠️ 技术架构

### 后端技术栈

- **FastAPI**：高性能异步 Web 框架，自动生成 OpenAPI 接口文档
- **SQLAlchemy 2.0**：ORM 框架，Mapped 类型注解 + DeclarativeBase 新式写法
- **mysqlclient / PyMySQL**：MySQL 驱动，双通道可切换
- **PyJWT / python-jose**：JWT 令牌签发与校验
- **PBKDF2-HMAC-SHA256**：10 万次迭代加盐慢哈希存储密码，内置密码复杂度校验
- **Pillow**：生成带干扰线的图形验证码
- **uvicorn**：ASGI 服务器，后端监听 8080 端口

### 前端技术栈

- **Vue 3**：组合式 API（Composition API）+ 单文件组件
- **Vite 5**：极速构建工具，开发环境通过 `/api` 代理解决跨域
- **Element Plus**：Vue 3 企业级组件库
- **Pinia**：状态管理，保存登录令牌、用户信息与菜单权限
- **Vue Router**：路由表 + 全局守卫，未登录拦截与菜单级权限校验
- **Axios**：请求拦截器自动注入 Bearer Token，响应拦截器统一处理 `{code, data, message}` 格式

### 架构特点

- **前后端分离**：前端 5173、后端 8080，通过 REST API 通信，Vite 代理转发
- **库存统一入口**：所有库存变更必经 `SysCore/inventory.py`，先更新批次表再追加流水，调用方控制事务边界
- **单据与库存分离**：采购订单、出入库单只是凭证，审核通过才驱动库存变动，当前库存唯一来源是 `drug_batch`
- **流水防篡改**：库存流水只提供插入接口，不提供修改删除，满足留存审计要求
- **统一响应与异常**：`BizError` 业务异常 + 全局异常处理，前后端约定统一响应结构
- **软删除机制**：业务单据通过 `is_deleted` 标记删除，审计日志永久保留

## ⚠️ 注意事项

### 安全提示

- 当前版本为**课程演示级别**，未经过生产环境安全加固，请勿直接用于真实医院业务
- 数据库连接串、JWT 密钥（`SECRET_KEY`）目前硬编码在配置文件中，生产环境应改为环境变量并更换密钥
- 图形验证码保存在进程内存中，多实例部署需替换为 Redis 等共享存储
- 初始密码 `123456` 仅用于快速体验，正式使用前必须修改为包含字母、数字与特殊字符的强密码
- 不要将 `.env`、密钥文件等提交到版本控制系统（已在 `.gitignore` 中忽略）

### 使用建议

- 首次运行先确认 MySQL 服务已启动、连接串与导入的库名一致，再启动后端
- 前端依赖较多，`npm install` 失败可切换国内 npm 镜像源后重试
- 业务数据均为测试造数，预警与采购建议的计算结果依赖这些数据，属正常现象
- 接口调试可使用根目录的 `test_main.http` 或 FastAPI 的 `/docs` 页面

## 🔍 调试与常见问题

1. **后端启动报数据库连接错误**：检查 MySQL 是否启动、`database.py` 中账号密码与库名是否正确、`his_drug.sql` 是否已导入
2. **`pip install` 安装 mysqlclient 失败**：Windows 缺少编译环境，改用 `pip install pymysql` 并把连接串前缀改为 `mysql+pymysql`
3. **前端页面接口 404 / 跨域**：确认后端运行在 8080，前端通过 Vite 代理访问，不要直接请求 8080 端口
4. **登录后提示无权限跳回首页**：该账号角色不包含当前菜单权限，更换对应角色账号或在用户管理中调整
5. **无法出入库并提示库房锁定**：该库房存在未完成的盘点单，先完成或撤销盘点
6. **401 登录已过期**：JWT 有效期为 2 小时，重新登录即可

## 📝 开发计划

- [x] 用户、库房、药品、供应商基础档案与审计日志
- [x] 批次库存与 FEFO/FIFO 出入库、过期自动拦截
- [x] 采购订单、验收入库、采购退货全流程
- [x] 请领调拨与库存盘点后端能力
- [x] 六类预警引擎与工作台仪表盘
- [ ] 库存盘点前端页面（后端接口已完成，前端路由待接入）
- [ ] 配置项迁移到环境变量（`.env`），移除硬编码密钥
- [ ] 验证码与登录态存储切换到 Redis
- [ ] 提供 Docker Compose 一键部署（MySQL + 后端 + 前端）
- [ ] 补充核心业务单元测试与接口自动化测试
- [ ] 增加预警消息通知与导出报表功能

## 🤝 贡献

欢迎提交 Issue 和 Pull Request，一起完善这个项目！

## 📄 License

MIT License
