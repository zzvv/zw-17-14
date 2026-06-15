# zw-017 智慧物业平台

## 技术栈
- 后端：Python 3.9 + FastAPI + SQLAlchemy + MySQL 8
- 前端：Vue 3 + Vite + Element Plus + Pinia + Vue Router + ECharts
- 数据库：MySQL 8

## 功能
- **数据看板**：小区/房屋/待缴账单/待处理报修统计，月度收入趋势，账单状态饼图
- **小区管理**：多小区档案、楼栋配置、房屋台账
- **房屋业主**：业主信息、入住状态、按小区/关键词筛选
- **收费管理**：收费项目配置（物业费/停车费/水电费等）、账单生成与缴费、逾期状态跟踪
- **报修工单**：业主报修登记、派单、处理进度跟踪、完成闭环
- **公告通知**：小区公告发布、置顶、有效期管理
- **访客预约**：访客登记、业主审批、签到签离管理
- **用户权限**：管理员/经理/员工/业主 多角色控制

## 快速开始
1. 创建 MySQL 数据库并导入 `backend/sql/init.sql`
2. 后端：`cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
3. 前端：`cd frontend && npm install && npm run dev`
4. 访问 http://localhost:5173
- 管理员账号：admin / 123456
- 经理账号：manager1 / 123456
- 员工账号：staff1 / 123456
