# 大学成绩管理系统（University Grade Management System）

《Java Web 应用》课程设计 —— 题目一：大学成绩管理系统

前后端分离架构：**Spring Boot 4.2 + Vue 3 + MySQL 8**，支持 Docker 一键部署。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Spring Boot 4.2.1（Spring Framework 7 / Jakarta EE）、Spring Data JPA、Spring Security 7、JWT（jjwt 0.13）、Lombok |
| 前端 | Vue 3.5、Vite 6、Element Plus、Pinia、Vue Router、Axios、ECharts 5 |
| 数据库 | MySQL 8.4（生产）/ H2 2.6（本地开发，MySQL 兼容模式） |
| 部署 | Docker + Docker Compose + Nginx |

## 功能

| 角色 | 功能 |
|---|---|
| 管理员 | 仪表盘（人数/成绩分布图表）、学生/教师/管理员账号管理（增删改查/重置密码/启停用）、学院/专业/班级管理、课程管理、开课排课管理、学期管理、全校成绩总览 |
| 教师 | 我的教学任务、成绩录入（平时/实验/期末自动折算总评，支持权重配置）、保存/提交/发布流程（发布后学生可见）、成绩统计分析（平均分/及格率/优秀率/分数段直方图） |
| 学生 | 我的成绩单（各学期成绩、绩点、挂科标记）、总绩点/已获学分统计、绩点趋势图、我的课表 |

成绩构成默认 **平时 20% + 实验 20% + 期末 60%**（可按开课任务配置），百分制转绩点：90→4.0，85→3.7，82→3.3，78→3.0，75→2.7，72→2.3，68→2.0，64→1.5，60→1.0，<60→0。

## 测试数据

`sql/` 目录包含建表脚本与全量测试数据（由 `tools/gen_data.py` 确定性生成）：

- 5 个学院、9 个专业、13 个班级、28 门课程、2 个学期
- 19 名教师、455 名学生、159 条开课记录、5180 条成绩记录

### 演示账号（密码统一 123456，管理员为 admin123）

| 账号 | 角色 | 说明 |
|---|---|---|
| `admin` / admin123 | 管理员 | 全部管理功能 |
| `T2023001` | 教师（陈志强 教授） | 含「操作系统-计科2301」**录入中**教学班，可现场演示成绩录入→提交→发布全流程 |
| `2023010101` | 学生（李华，计科2301） | 学霸示例，总绩点约 3.8 |
| `2023010102` | 学生（王芳，计科2301） | 偏科示例，数据结构挂科，可演示挂科与绩点影响 |

## 目录结构

```
GradeManagement/
├── backend/                # Spring Boot 4 后端
│   ├── src/main/java/com/jxust/grade/
│   │   ├── controller/     # 控制器（admin/teacher/student/auth/common）
│   │   ├── service/        # 业务逻辑（成绩计算、GPA、统计）
│   │   ├── repo/           # Spring Data JPA 仓库
│   │   ├── entity/         # 实体（用户/学院/专业/班级/课程/学期/开课/成绩）
│   │   ├── security/       # JWT 工具、认证过滤器
│   │   ├── config/         # Spring Security 配置
│   │   └── dto/            # 请求/响应对象
│   ├── src/main/resources/ # application.yml + schema.sql + data.sql（dev 用）
│   └── Dockerfile
├── frontend/               # Vue 3 前端
│   ├── src/views/admin|teacher|student/   # 按角色分页面
│   ├── src/layout/         # 响应式布局（桌面侧栏/移动端抽屉）
│   └── Dockerfile + nginx.conf
├── sql/                    # 建表脚本(01_schema.sql)与测试数据(02_data.sql)
├── docker-compose.yml      # 一键编排 MySQL + 后端 + 前端
└── tools/                  # 数据生成脚本 gen_data.py
```

## 快速开始

### 方式一：Docker 部署（推荐演示）

```bash
# 需已安装 Docker Desktop 或 docker + docker compose
docker compose up -d --build
# 首次启动 MySQL 自动执行 sql/ 下的建表与测试数据脚本
# 浏览器访问 http://localhost （前端），后端接口 http://localhost:18080/api
```

### 方式二：本地开发

```bash
# 后端（H2 内存兼容模式，无需 MySQL；首次启动自动执行 schema.sql + data.sql）
cd backend
mvn spring-boot:run -Dspring-boot.run.profiles=dev
# 或使用 JDK 17+ 直接运行：java -jar target/*.jar --spring.profiles.active=dev

# 前端
cd frontend
npm install
npm run dev        # 访问 http://localhost:5173
```

> 使用 MySQL 时：执行 `sql/01_schema.sql` 与 `sql/02_data.sql` 初始化 `grade_db` 库，
> 并通过 `SPRING_DATASOURCE_URL/USERNAME/PASSWORD` 环境变量配置连接。

## 数据库设计

10 张表：`college`（学院）、`major`（专业）、`clazz`（班级）、`sys_user`（用户）、`teacher`（教师档案）、`student`（学生档案）、`course`（课程）、`semester`（学期）、`teaching`（开课/教学任务）、`score`（成绩）。

## 界面预览

运行截图见 `screenshots/` 目录与设计报告附录。
