# -*- coding: utf-8 -*-
"""
生成《大学成绩管理系统》课程设计报告 Word 文档
结构严格遵循模板：封面 → 目录(TOC域) → 一~七章 → 附录
生成后需用 WPS COM 更新目录域（tools/make_report.py 内置 finalize_toc()）
"""
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(BASE, "screenshots")
ASSETS = os.path.join(BASE, "report_assets")
OUT_PATH = os.path.join(BASE, "大学成绩管理系统课程设计报告.docx")

doc = Document()

# ---------------- 全局样式 ----------------
normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal.font.size = Pt(12)  # 小四
normal.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
normal.paragraph_format.line_spacing = Pt(20)  # 行距 20 磅

for name, size in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)):
    st = doc.styles[name]
    st.font.name = "黑体"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "黑体")
    st.paragraph_format.space_before = Pt(size == 14 and 14 or 8)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = Pt(20)

sec = doc.sections[0]
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.8)
sec.right_margin = Cm(2.6)


# ---------------- 工具函数 ----------------
def h1(text):
    doc.add_heading(text, level=1)


def h2(text):
    doc.add_heading(text, level=2)


def h3(text):
    doc.add_heading(text, level=3)


def p(text, bold=False, center=False, indent=True, size=12, name="宋体"):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent and not center:
        para.paragraph_format.first_line_indent = Pt(size * 2)
    run = para.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    return para


def bullet(text):
    para = doc.add_paragraph()
    para.paragraph_format.left_indent = Pt(18)
    para.paragraph_format.line_spacing = Pt(20)
    run = para.add_run("• " + text)
    run.font.size = Pt(12)
    return para


def code(text):
    for line in text.rstrip("\n").split("\n"):
        para = doc.add_paragraph()
        para.paragraph_format.line_spacing = Pt(14)
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.left_indent = Pt(6)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F4F5F7")
        para._p.get_or_add_pPr().append(shd)
        run = para.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def table(headers, rows, widths=None, font_size=10.5):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, text in enumerate(headers):
        cell = t.rows[0].cells[j]
        cell.text = ""
        run = cell.paragraphs[0].add_run(text)
        run.font.bold = True
        run.font.size = Pt(font_size)
        run.font.name = "宋体"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, row in enumerate(rows):
        for j, text in enumerate(row):
            cell = t.rows[i + 1].cells[j]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(text))
            run.font.size = Pt(font_size)
            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    return t


def img(path, caption, width_cm=15.5):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(6)
    para.add_run().add_picture(path, width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    run = cap.add_run(caption)
    run.font.size = Pt(10.5)
    run.font.bold = True


def pagebreak():
    doc.add_page_break()


def insert_toc():
    para = doc.add_paragraph()
    run = para.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "（目录将在 WPS 中打开后自动更新页码）"
    fld3 = OxmlElement("w:fldChar"); fld3.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2); run._r.append(t); run._r.append(fld3)


# ==================== 封面 ====================
for _ in range(4):
    doc.add_paragraph()
p("江西理工大学工业软件学院", size=22, name="黑体", center=True, indent=False)
doc.add_paragraph()
p("《Java Web应用》", size=26, name="黑体", center=True, indent=False)
p("课程设计报告", size=26, name="黑体", center=True, indent=False)
p("2026-2027学年第一学期", size=16, name="黑体", center=True, indent=False)
for _ in range(3):
    doc.add_paragraph()

cover_items = [("课程名称", "Java Web应用", False), ("题　　目", "大学成绩管理系统", False),
               ("专业班级", "", True), ("姓　　名", "", True), ("学　　号", "", True),
               ("指导教师", "刘廷苍", False)]
for label, value, blank in cover_items:
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.line_spacing = Pt(30)
    run = para.add_run(label + "：")
    run.font.size = Pt(15)
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    if blank:
        r2 = para.add_run("　　　　　　　　　")
        r2.font.size = Pt(15)
        r2.underline = True
    else:
        r2 = para.add_run(value)
        r2.font.size = Pt(15)
        r2.underline = True

doc.add_paragraph()
p("2026年12月31日", size=15, center=True, indent=False)
pagebreak()

# ==================== 目录 ====================
p("目  录", size=14, name="黑体", center=True, indent=False)
insert_toc()
pagebreak()

# ==================== 一、引言 ====================
h1("一 引言")
h2("1.1 项目介绍")
p("成绩管理是高校教学管理中最核心、数据量最大、涉及角色最多的业务之一。传统纸质登记或单机 Excel 表格的"
  "管理方式存在数据分散、统计困难、难以追溯、无法实时共享等问题。随着高校教学规模的扩大与信息化建设的推进，"
  "构建一套覆盖多学院、多专业、多班级、多课程的教学成绩管理系统，实现成绩数据的统一存储、分级录入、"
  "自动统计与在线查询，具有重要的现实意义。")
p("本系统面向高校教学场景，实现管理员、教师、学生三类角色的全流程成绩管理：管理员负责学院、专业、班级、"
  "课程、学期等基础数据维护与全校教学任务的排课管理；教师承担所授课程的成绩录入，成绩按“平时成绩 + 实验成绩 + "
  "期末成绩”加权自动折算总评，经“保存→提交→发布”流程后向学生开放查询，并支持对正考不及格学生发布后录入补考、"
  "重修成绩（补考及格按 60 分记载、重修按实际分数记载）；学生可在线查询本人各学期成绩单、补考/重修标记、"
  "课程绩点、加权平均绩点（GPA）与课表。系统内置 5 个学院、9 个专业、13 个班级、28 门课程、19 名教师、"
  "455 名学生及 5180 条成绩记录的全量测试数据，覆盖正常、优秀、挂科、补考、重修等各类成绩分布场景。")
p("系统采用前后端分离架构：后端基于 Spring Boot 4.2 构建 RESTful 接口，使用 Spring Security 7 与 JWT "
  "实现无状态认证与角色权限控制；前端基于 Vue 3 + Element Plus 构建响应式界面，使用 ECharts 实现成绩分布、"
  "绩点趋势等可视化统计；数据存储采用 MySQL 8.4，本地开发可使用 H2 数据库（MySQL 兼容模式）快速启动；"
  "整套系统通过 Docker Compose 一键编排部署，满足课程设计“部署在 Docker 中演示”的要求。")
h2("1.2 系统开发环境")
table(
    ["类别", "名称与版本"],
    [
        ["操作系统", "Windows 11 Home 23H2"],
        ["开发工具", "IntelliJ IDEA 2025.3.3（后端）、VS Code（前端）"],
        ["JDK", "OpenJDK 25（编译目标 Java 17+，兼容 Spring Boot 4 要求）"],
        ["后端框架", "Spring Boot 4.2.1（Spring Framework 7 / Jakarta EE）、Spring Data JPA、Spring Security 7"],
        ["前端框架", "Vue 3.5 + Vite 6 + Element Plus 2.9 + Pinia + Vue Router 4 + Axios + ECharts 5"],
        ["构建工具", "Maven 3.9（阿里云镜像加速）、npm 11（npmmirror 镜像）"],
        ["数据库", "MySQL 8.4（生产）/ H2 2.6（本地开发，MySQL 兼容模式）"],
        ["容器部署", "Docker + Docker Compose、Nginx 1.27"],
        ["版本管理", "Git + GitHub"],
    ],
    widths=[3.5, 11.5],
)
h2("1.3 主要技术与工具简介")
p("（1）Spring Boot 4.2：基于 Spring Framework 7 的快速应用开发框架，自动装配大幅简化配置，本次采用 "
  "Web、Data JPA、Security、Validation 等起步依赖构建 RESTful 服务。")
p("（2）Spring Data JPA：以 Hibernate 为实现的 ORM 持久层框架，通过 Repository 接口派生查询与 JPQL "
  "自定义查询完成数据访问，无需手写 SQL，与 H2/MySQL 双数据库自动适配。")
p("（3）Spring Security 7 + JWT：基于过滤链的安全框架，配合 jjwt 库签发与校验 JSON Web Token，实现"
  "无状态认证；按 URL 规则区分 ADMIN/TEACHER/STUDENT 三类角色的访问权限；密码采用 BCrypt 单向散列存储。")
p("（4）Vue 3 + Vite：组合式 API 的前端框架与极速构建工具，组件化开发，路由懒加载；Element Plus 提供"
  "企业级表单、表格、弹窗组件；Pinia 管理登录态；Axios 统一封装请求拦截与错误提示。")
p("（5）ECharts：可视化图表库，用于管理员仪表盘（学院人数饼图、成绩分布柱状图）、教师成绩统计直方图、"
  "学生绩点趋势折线图。")
p("（6）MySQL 8.4 / H2：生产环境使用 MySQL 8.4 持久化存储；开发环境使用 H2 文件库的 MySQL 兼容模式，"
  "无需安装数据库即可启动系统。")
p("（7）Docker：后端、前端分别构建镜像，与 MySQL 一起由 docker-compose 编排，实现一键部署演示。")

# ==================== 二、需求分析 ====================
h1("二 需求分析")
h2("2.1 功能需求")
h3("2.1.1 角色与总体功能")
p("系统用户分为管理员、教师、学生三类角色，各角色功能如下表所示。")
table(
    ["角色", "功能模块", "功能说明"],
    [
        ["管理员", "仪表盘", "学生/教师/课程/班级/开课/成绩总量统计，各学院学生人数分布饼图，本学期已发布成绩分数段分布柱状图"],
        ["管理员", "用户管理", "学生、教师、管理员账号的新增、编辑、删除、重置密码（默认123456）、启用/禁用"],
        ["管理员", "基础数据", "学院、专业、班级、课程、学期五类基础数据的增删改查（含级联删除保护）"],
        ["管理员", "开课管理", "教学任务排课：为某学期某班级指定课程与授课教师，配置平时/实验/期末成绩权重"],
        ["管理员", "成绩总览", "按学期、学院、班级、课程、学号/姓名多条件组合查询全校成绩，分页展示"],
        ["教师", "我的课程", "查看本人全部教学任务及成绩录入进度"],
        ["教师", "成绩录入", "按班级名单录入平时/实验/期末成绩，前端实时折算总评；支持保存、提交、发布、退回"],
        ["教师", "补考/重修录入", "成绩发布后对正考不及格学生录入补考/重修成绩（补考及格按 60 分记载，重修按实际分数记载）"],
        ["教师", "成绩统计", "平均分、最高/最低分、及格率、优秀率及分数段分布直方图"],
        ["学生", "我的成绩", "分学期查询成绩单，显示课程绩点、学期绩点、总平均绩点、已获学分与挂科标记及补考/重修成绩标签"],
        ["学生", "绩点趋势", "各学期加权平均绩点折线图"],
        ["学生", "我的课表", "查询本学期（或历史学期）修读课程及授课教师"],
        ["通用", "个人中心", "查看个人信息、修改密码（修改后需重新登录）"],
    ],
    widths=[2, 2.5, 10.5],
)
h3("2.1.2 核心业务流程")
p("（1）登录认证流程：用户在登录页输入用户名（学号/工号/admin）与密码 → 前端 Axios 携带 JSON 请求登录接口 "
  "→ 后端校验 BCrypt 密码与账号状态 → 签发 24 小时有效期 JWT 并返回用户信息 → 前端将令牌存入 localStorage，"
  "此后每次请求在 Authorization 头携带令牌 → 后端 JwtAuthFilter 解析令牌并写入安全上下文 → 按角色匹配 URL 权限。")
p("（2）成绩录入发布流程：教师进入“我的课程”→选择教学任务进入录入页 → 按班级名单逐项填写平时/实验/期末成绩，"
  "前端按权重实时计算总评 → 点击“保存”批量提交（仅保存，学生不可见）→ 全部录完后“提交”（进入已提交状态）→ "
  "“发布”（校验全班均已录入后允许发布，此后学生可见且不可修改）。若提交后发现问题，可“退回录入”修改后再发布。")
p("（3）补考/重修流程：成绩发布后，教师对正考总评不及格的学生在录入页补录补考成绩 → 补考及格者该课程按 60 分"
  "记载总评；补考仍不及格的学生可继续录入重修成绩，重修成绩按实际分数记载并覆盖补考成绩 → 学生成绩单中显示"
  "补考/重修分数与标签，绩点、已获学分、不及格统计均按最终有效成绩计算。")
h3("2.1.3 业务规则")
p("（1）成绩构成：每门课程的总评成绩由平时、实验、期末三部分按权重加权计算，权重由开课任务配置，"
  "默认平时 20% + 实验 20% + 期末 60%（无实验环节的考查课可设实验权重为 0），公式为：")
p("总评成绩 = 平时成绩×平时权重 + 实验成绩×实验权重 + 期末成绩×期末权重（四舍五入保留 1 位小数）",
  center=True, indent=False)
p("（2）绩点映射：百分制总评按学校常用五级制折算课程绩点，规则如下表：")
table(
    ["百分制总评", "≥90", "85-89", "82-84", "78-81", "75-77", "72-74", "68-71", "64-67", "60-63", "<60"],
    [["绩点", "4.0", "3.7", "3.3", "3.0", "2.7", "2.3", "2.0", "1.5", "1.0", "0"]],
    widths=[2.4, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15],
    font_size=10,
)
p("（3）平均绩点 GPA：学期/累计平均绩点按学分加权计算：GPA = Σ(课程绩点×学分) / Σ学分（保留 2 位小数）。")
p("（4）挂科认定：总评成绩低于 60 分记为不及格，该课程绩点记 0，不计入已获学分；学生成绩单对不及格科目"
  "以红色高亮显示。")
p("（5）发布完整性：成绩发布前必须保证教学班内全部学生均已录入成绩，否则拒绝发布并提示未录入人数。")
p("（6）补考规则：正考总评不及格（<60）的学生，成绩发布后由教师录入补考成绩；补考及格（≥60）者该课程总评按 "
  "60 分记载，补考不及格者按补考实际分数记载；正考总评及格的学生不允许录入补考成绩。")
p("（7）重修规则：补考仍不及格的学生可参加重修，重修成绩按实际分数记载；有效总评优先级为“重修 > 补考 > "
  "正考总评”，学生端课程绩点、平均绩点、已获学分与不及格统计均按有效总评计算。")
h2("2.2 非功能需求")
p("（1）性能需求：在 5000 余条成绩数据规模下，常规查询接口响应时间不超过 1 秒；列表接口统一分页"
  "（默认每页 10~50 条可调），避免大数据量一次性加载；图表数据采用服务端聚合后下发。")
p("（2）安全性需求：密码采用 BCrypt 单向散列存储，数据库泄露也不可逆；认证采用 JWT 无状态令牌，过期自动失效；"
  "接口按角色实施 URL 级权限控制，越权访问返回 403；所有输入均做参数校验（非空、数值范围 0-100、"
  "枚举值合法性），防止脏数据入库；删除操作有业务完整性保护（存在下级数据时拒绝删除）并有二次确认。")
p("（3）可用性需求：界面遵循 Element Plus 设计规范，操作有明确的成功/失败提示与二次确认；表单带校验规则；"
  "支持键盘回车登录；移动端可正常完成成绩查询等核心操作。")
p("（4）兼容性需求：适配 768px 以上桌面端与移动端浏览器（Edge/Chrome 内核一致）；接口返回 JSON 统一结构，"
  "便于后续扩展。")
p("（5）可维护性需求：前后端完全分离、后端按 controller/service/repo/dto/entity 分层，职责单一，"
  "便于二次开发；配置文件区分开发（H2）与生产（MySQL）环境。")

# ==================== 三、系统设计 ====================
h1("三 系统设计")
h2("3.1 系统总体结构")
p("系统采用前后端分离的 B/S 架构，由浏览器客户端、Nginx 接入层、Spring Boot 服务层、MySQL 数据层四部分组成，"
  "并通过 Docker Compose 编排为三个容器部署，总体结构如下图所示。")
img(os.path.join(ASSETS, "arch.png"), "图3-1 系统总体架构图", 15.5)
p("（1）客户端层：Vue 3 单页应用，负责界面渲染与交互，通过 Axios 携带 JWT 调用后端接口；PC 与移动端共用一套代码，"
  "通过 CSS 媒体查询与栅格实现响应式。")
p("（2）接入层：Nginx 负责托管前端静态资源（gzip 压缩、SPA 路由回退），并将 /api 请求反向代理至后端容器，"
  "实现同源访问。")
p("（3）服务层：Spring Boot 提供 RESTful 接口，安全过滤链完成 JWT 认证与角色授权；Controller 接收请求并校验参数，"
  "Service 承载成绩计算、绩点统计、状态流转等业务逻辑，Repository 通过 JPA 完成持久化。")
p("（4）数据层：MySQL 8.4 存储 10 张业务表，首次启动自动执行 sql/ 目录下的建表与测试数据脚本。")

h2("3.2 功能模块划分与设计")
p("系统按角色划分为管理员模块、教师模块、学生模块与公共模块四大部分，模块与页面组织如下图所示。")
table(
    ["模块", "页面", "说明"],
    [
        ["公共模块", "登录页、个人中心", "登录认证、个人信息查看、修改密码"],
        ["管理员模块", "仪表盘、用户管理、学院专业班级、课程管理、开课管理、学期管理、成绩总览", "7 个管理页面，覆盖全部管理职能"],
        ["教师模块", "我的课程、成绩录入、成绩统计", "教学任务列表，录入/提交/发布流程，统计图表"],
        ["学生模块", "我的成绩、我的课表", "成绩单与绩点统计、修读课程查询"],
    ],
    widths=[2.5, 5, 7.5],
)
h3("3.2.1 表现层设计（接口设计）")
p("接口遵循 REST 风格，统一前缀 /api，返回统一响应结构 Result{code, message, data}（code=200 表示成功），"
  "列表接口统一返回 PageVO{total, rows}。主要接口如下表：")
table(
    ["方法", "接口路径", "权限", "说明"],
    [
        ["POST", "/api/auth/login", "公开", "登录，返回 JWT 与用户信息"],
        ["GET", "/api/auth/me", "登录用户", "获取当前用户信息"],
        ["PUT", "/api/auth/password", "登录用户", "修改密码"],
        ["GET", "/api/common/semesters|colleges|majors|classes|courses|teachers", "登录用户", "基础数据下拉选项"],
        ["GET", "/api/admin/stats", "管理员", "仪表盘统计（人数、分布、平均分）"],
        ["GET/POST/PUT/DELETE", "/api/admin/users", "管理员", "用户分页查询与增删改、重置密码、启停用"],
        ["GET/POST/PUT/DELETE", "/api/admin/colleges|majors|classes|courses|semesters", "管理员", "基础数据管理"],
        ["GET/POST/PUT/DELETE", "/api/admin/teachings", "管理员", "教学任务（开课）管理"],
        ["GET", "/api/admin/scores", "管理员", "全校成绩多条件分页总览"],
        ["GET", "/api/teacher/teachings", "教师", "我的教学任务"],
        ["GET", "/api/teacher/teachings/{id}/scores", "教师(本人)", "成绩录入名单（学生+已有成绩）"],
        ["PUT", "/api/teacher/teachings/{id}/scores", "教师(本人)", "批量保存成绩（自动折算总评）"],
        ["PUT", "/api/teacher/teachings/{id}/makeup-scores", "教师(本人)", "批量保存补考/重修成绩（仅已发布教学班、正考不及格学生）"],
        ["PUT", "/api/teacher/teachings/{id}/status", "教师(本人)", "提交/发布/退回录入"],
        ["GET", "/api/teacher/teachings/{id}/stats", "教师(本人)", "成绩统计分析"],
        ["GET", "/api/student/scores", "学生", "我的成绩单与绩点（按学期筛选）"],
        ["GET", "/api/student/gpa", "学生", "各学期绩点趋势"],
        ["GET", "/api/student/schedule", "学生", "我的课表"],
    ],
    widths=[3.2, 6, 2.2, 3.6],
    font_size=10,
)
h3("3.2.2 业务层设计（核心业务逻辑、方法实现）")
p("业务层共 5 个服务类，职责划分如下：")
table(
    ["服务类", "职责"],
    [
        ["AuthService", "登录认证（BCrypt 校验、签发 JWT）、当前用户信息组装、修改密码"],
        ["UserManageService", "三类用户档案的创建/编辑/删除/重置密码/启停用，删除保护（有教学任务的教师、唯一管理员不可删）"],
        ["TeachingService", "教学任务排课与维护：课程/教师/班级/学期存在性校验、同课程同班同学期去重、权重配置"],
        ["ScoreService", "成绩核心逻辑：批量录入与总评折算、状态流转（保存→提交→发布）、完整性校验、补考/重修成绩录入与有效成绩折算、分布统计、学生成绩单与绩点（GPA）、课表、管理员成绩总览"],
        ["DashboardService", "仪表盘聚合统计：各类计数、学院学生分布、分数段分布、平均分"],
    ],
    widths=[4, 11],
)
p("核心业务方法说明：")
p("（1）calcTotal()：按教学任务配置的权重加权计算总评。保存成绩时后端重新计算，前端仅做展示，保证数据一致。")
p("（2）changeStatus()：状态机 OPEN（录入中）→ SUBMITTED（已提交）→ PUBLISHED（已发布）。发布前校验"
  "score 记录数等于班级学生数，否则拒绝并提示缺录人数；已发布不允许退回录入，提交状态可退回修改。")
p("（3）pointOf()：按 2.1.3 节映射表将百分制总评折算为课程绩点；gpa() 按学分加权计算平均绩点。")
p("（4）mustOwn()：教师端所有教学任务操作先校验当前登录教师与教学任务的归属关系，防止越权修改他人成绩。")
p("（5）saveMakeupScores()：成绩发布后录入补考/重修成绩，校验教学班已发布、学生正考总评不及格、"
  "补考及格不可再录重修、分数 0-100，批量更新补考/重修两列；")
p("（6）effectiveScore()：计算有效总评（重修 > 补考 > 正考总评，补考及格按 60 分记载），学生成绩单、绩点、"
  "学分与不及格统计统一基于有效总评；scoreRemark() 生成“补考/重修”标签。")
h3("3.2.3 持久层设计（Repository 接口）")
p("持久层采用 Spring Data JPA，10 个实体类与数据表一一映射，共 10 个 Repository 接口。关键数据访问方法如下表：")
table(
    ["Repository", "关键方法", "说明"],
    [
        ["UserRepository", "search(role, kw, pageable)", "JPQL 动态条件（角色+用户名/姓名模糊）分页查询"],
        ["ScoreRepository", "findByTeachingIdAndStudentIdIn", "成绩批量保存时的增量更新查询"],
        ["ScoreRepository", "findByTeachingIdIn(tids, pageable)", "管理员成绩总览分页查询"],
        ["ScoreRepository", "findByStudentIdAndTeachingIdIn", "学生成绩单批量查询"],
        ["TeachingRepository", "existsByCourseIdAndClazzIdAndSemesterId", "排课唯一性校验"],
        ["StudentRepository", "findByClazzIdOrderByStudentNoAsc", "按班级名单列出学生（成绩录入）"],
    ],
    widths=[4, 6, 5],
    font_size=10,
)

h2("3.3 数据库设计")
h3("3.3.1 E-R图")
img(os.path.join(ASSETS, "er.png"), "图3-2 系统 E-R 图", 15.5)
p("核心实体及关系说明：")
p("（1）学院 college 1:N 专业 major 1:N 班级 clazz 1:N 学生 student，构成“学院—专业—班级—学生”四级"
  "组织层级；学生档案通过 user_id 与系统用户 1:1 关联，用户表集中保存登录凭据与角色。")
p("（2）教学任务 teaching 是课程 course、教师 teacher、班级 clazz、学期 semester 四个实体间的关联实体"
  "（多对多关系的分解），一条 teaching 记录表示“某学期某教师给某班级讲授某课程”，并保存成绩权重与发布状态。")
p("（3）成绩 score 关联教学任务与学生（teaching_id + student_id 唯一约束），保存平时、实验、期末与总评成绩，"
  "并增加补考成绩（makeup_score）、重修成绩（retake_score）两列，支撑正考不及格后的补考/重修成绩覆盖与追溯；"
  "教师档案 teacher 与用户 1:1 关联，保存工号与职称。")
h3("3.3.2 数据表结构")
p("系统共 10 张数据表，结构如下（PK：主键，FK：外键）：")
tables_schema = [
    ("college 学院表", ["id BIGINT PK 自增", "name VARCHAR(64) 学院名称（唯一）", "dean VARCHAR(32) 院长"]),
    ("major 专业表", ["id BIGINT PK 自增", "name VARCHAR(64) 专业名称", "college_id BIGINT FK 所属学院"]),
    ("clazz 班级表", ["id BIGINT PK 自增", "name VARCHAR(64) 班级名称（唯一）", "major_id BIGINT FK 所属专业", "grade_year INT 年级", "counselor VARCHAR(32) 辅导员"]),
    ("sys_user 用户表", ["id BIGINT PK 自增", "username VARCHAR(64) 用户名（唯一）", "password VARCHAR(100) BCrypt 密码", "real_name VARCHAR(64) 姓名", "role VARCHAR(16) 角色", "college_id BIGINT 所属学院", "enabled BOOLEAN 是否启用"]),
    ("teacher 教师档案表", ["id BIGINT PK 自增", "user_id BIGINT FK 用户（唯一）", "teacher_no VARCHAR(32) 工号（唯一）", "title VARCHAR(32) 职称"]),
    ("student 学生档案表", ["id BIGINT PK 自增", "user_id BIGINT FK 用户（唯一）", "student_no VARCHAR(32) 学号（唯一）", "clazz_id BIGINT FK 班级", "gender VARCHAR(8) 性别", "enroll_year INT 入学年级"]),
    ("course 课程表", ["id BIGINT PK 自增", "code VARCHAR(32) 课程编号（唯一）", "name VARCHAR(64) 课程名称", "credit DECIMAL(4,1) 学分", "hours INT 学时", "course_type VARCHAR(16) 性质", "exam_type VARCHAR(8) 考核方式", "college_id BIGINT FK 开课学院"]),
    ("semester 学期表", ["id BIGINT PK 自增", "name VARCHAR(32) 学期名称（唯一）", "start_date/end_date DATE 起止日期", "is_current BOOLEAN 是否当前学期"]),
    ("teaching 教学任务表", ["id BIGINT PK 自增", "course_id/teacher_id/clazz_id/semester_id BIGINT FK", "usual_weight/exp_weight/final_weight DECIMAL(3,2) 权重", "status VARCHAR(16) 状态", "唯一约束 (course_id, clazz_id, semester_id)"]),
    ("score 成绩表", ["id BIGINT PK 自增", "teaching_id BIGINT FK 教学任务", "student_id BIGINT FK 学生", "usual_score/exp_score/final_score/total_score DECIMAL(5,1)", "makeup_score/retake_score DECIMAL(5,1) 补考/重修成绩", "updated_at DATETIME 更新时间", "唯一约束 (teaching_id, student_id)"]),
]
for title, fields in tables_schema:
    p(title, bold=True)
    table(["字段", "说明"], [[f, ""] for f in fields], widths=[8.5, 6.5], font_size=10)
    doc.add_paragraph()

h2("3.4 界面设计")
p("界面设计遵循现代 Web 交互设计规范：")
p("（1）整体布局：登录页采用渐变背景+居中卡片；登录后为主框架布局——左侧深色侧边菜单栏（按角色渲染菜单），"
  "顶部为页面标题与用户信息下拉（个人中心/退出登录），主体为内容区。")
p("（2）响应式设计：桌面端（≥768px）侧边栏可折叠；移动端（<768px）侧边栏收起，以左上角汉堡按钮打开抽屉菜单；"
  "统计卡片与图表容器采用栅格（:xs=12/:md=4 等）自适应换行；表格保留核心列并提供横向滚动；"
  "工具栏使用 flex-wrap 自动换行。")
p("（3）交互反馈：所有提交按钮带 loading 状态；删除、发布、重置密码等敏感操作均二次确认；"
  "成功/失败以 Message 提示；不及格成绩红色高亮；教学任务状态以彩色标签区分（录入中/已提交/已发布）。")
p("（4）表单体验：登录页回车提交、演示账号一键填充；录入页使用数字输入框（步进 0.1、范围 0-100），"
  "总评成绩随输入实时计算；级联下拉（学院→专业→班级）联动过滤选项。")

# ==================== 四、系统实现 ====================
h1("四 系统实现")
h2("4.1 开发环境配置")
p("（1）后端环境：安装 OpenJDK 17+（本项目使用 JDK 25）；配置 Maven settings.xml 使用阿里云镜像加速依赖下载；"
  "因 JDK 23+ 默认关闭注解处理，pom.xml 中为 maven-compiler-plugin 显式配置 -proc:full 参数以支持 Lombok。")
p("（2）前端环境：安装 Node.js 20+；npm 配置 npmmirror 国内镜像；vite.config.js 配置 /api 开发代理指向后端"
  "（默认 http://localhost:8080，可通过 VITE_API_TARGET 环境变量覆盖）。")
p("（3）数据库环境：生产使用 MySQL 8.4（utf8mb4 字符集）；开发使用 H2 文件库 MySQL 兼容模式，"
  "spring.sql.init.mode=always 使每次启动自动重建表并装载测试数据，保证环境可复现。")
p("后端关键依赖如下表：")
table(
    ["依赖", "版本", "用途"],
    [
        ["spring-boot-starter-web", "4.2.1", "Web 服务与 REST 接口"],
        ["spring-boot-starter-data-jpa", "4.2.1", "ORM 持久层（Hibernate）"],
        ["spring-boot-starter-security", "4.2.1", "安全过滤链与 BCrypt"],
        ["spring-boot-starter-validation", "4.2.1", "请求参数校验"],
        ["jjwt-api/impl/jackson", "0.13.0", "JWT 签发与解析"],
        ["mysql-connector-j / h2", "—", "MySQL 驱动 / H2 开发库"],
        ["lombok", "1.18.48", "简化实体样板代码"],
    ],
    widths=[6.5, 2.5, 6],
    font_size=10,
)

h2("4.3 主要功能模块实现")
h3("4.3.1 用户登录/注册模块")
p("登录模块采用 Spring Security 7 过滤链 + JWT 无状态认证实现。核心配置如下：")
code("""@Configuration
@EnableWebSecurity
public class SecurityConfig {
    @Bean
    public PasswordEncoder passwordEncoder() { return new BCryptPasswordEncoder(); }

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http, JwtAuthFilter jwtAuthFilter) {
        http.csrf(csrf -> csrf.disable())
            .cors(Customizer.withDefaults())
            .sessionManagement(sm -> sm.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/auth/login").permitAll()
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .requestMatchers("/api/teacher/**").hasRole("TEACHER")
                .requestMatchers("/api/student/**").hasRole("STUDENT")
                .anyRequest().authenticated())
            .exceptionHandling(e -> e
                .authenticationEntryPoint((req, res, ex) -> writeJson(res, 401, "未登录或登录已过期"))
                .accessDeniedHandler((req, res, ex) -> writeJson(res, 403, "无权限访问")))
            .addFilterBefore(jwtAuthFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }
}""")
p("JwtAuthFilter 解析请求头中的 Bearer 令牌，校验签名与有效期后从数据库加载用户并写入安全上下文；"
  "JwtUtil 使用 HMAC-SHA256 密钥签发含 userId、角色声明的 24 小时令牌。前端 axios 请求拦截器自动附加令牌，"
  "响应拦截器统一处理 401（跳转登录页）与业务错误提示。")
h3("4.3.2 业务功能模块1：成绩录入与发布")
p("教师端成绩录入是本系统最核心的业务模块，实现批量保存与三态流转（OPEN→SUBMITTED→PUBLISHED）。"
  "保存时后端按教学任务权重重新折算总评，核心代码如下：")
code("""@Transactional
public void saveScores(Long teachingId, ScoreSaveRequest req) {
    Teaching teaching = mustOwn(teachingId);          // 校验教师归属
    if (!"OPEN".equals(teaching.getStatus()))
        throw new BizException("当前教学班状态为" + statusText(teaching.getStatus()) + "，成绩不可修改");
    Map<Long, Score> existing = scoreRepository
        .findByTeachingIdAndStudentIdIn(teachingId, studentIds).stream()
        .collect(Collectors.toMap(Score::getStudentId, Function.identity()));
    for (ScoreItemRequest item : req.scores()) {
        if (!validIds.contains(item.studentId())) throw new BizException("学生不属于该教学班");
        checkRange(item.usualScore(), "平时成绩");     // 0-100 校验
        checkRange(item.expScore(), "实验成绩");
        checkRange(item.finalScore(), "期末成绩");
        Score score = existing.getOrDefault(item.studentId(), new Score());
        score.setUsualScore(item.usualScore());       // 增量更新
        score.setExpScore(item.expScore());
        score.setFinalScore(item.finalScore());
        score.setTotalScore(calcTotal(teaching, item)); // 按权重折算总评
        score.setUpdatedAt(LocalDateTime.now());
        toSave.add(score);
    }
    scoreRepository.saveAll(toSave);                  // 批量持久化
}""")
p("发布操作通过 changeStatus() 完成，发布前执行完整性校验：")
code("""if ("PUBLISHED".equals(status)) {
    long clazzCount = studentRepository.countByClazzId(teaching.getClazzId());
    long scoreCount  = scoreRepository.findByTeachingId(teachingId).size();
    if (scoreCount < clazzCount)
        throw new BizException("还有 " + (clazzCount - scoreCount) + " 名学生未录入成绩，无法发布");
}""")
p("前端录入页以表格呈现班级名单（学号、姓名固定列），三列数字输入框绑定平时/实验/期末成绩，"
  "总评列通过 computed 实时计算并高亮不及格分数；顶部工具栏提供“保存/提交/发布/退回录入”按钮，"
  "已发布状态下输入框整体禁用。")
h3("4.3.3 业务功能模块2：成绩查询与绩点统计")
p("学生端成绩查询按学期筛选已发布的教学任务，关联课程信息后计算课程绩点与平均绩点，核心实现如下：")
code("""/** 百分制 -> 绩点 */
public static BigDecimal pointOf(BigDecimal total) {
    if (total == null) return null;
    double t = total.doubleValue();
    if (t >= 90) return new BigDecimal("4.0");
    if (t >= 85) return new BigDecimal("3.7");
    if (t >= 82) return new BigDecimal("3.3");
    if (t >= 78) return new BigDecimal("3.0");
    if (t >= 75) return new BigDecimal("2.7");
    if (t >= 72) return new BigDecimal("2.3");
    if (t >= 68) return new BigDecimal("2.0");
    if (t >= 64) return new BigDecimal("1.5");
    if (t >= 60) return new BigDecimal("1.0");
    return BigDecimal.ZERO;
}

/** 学分加权平均绩点 */
private BigDecimal gpa(List<StudentScoreRow> rows, Map<Long, Course> courseMap) {
    BigDecimal creditSum = ZERO, weighted = ZERO;
    for (StudentScoreRow r : rows) {
        if (r.totalScore() == null) continue;
        BigDecimal credit = creditByCode.getOrDefault(r.courseCode(), ZERO);
        creditSum = creditSum.add(credit);
        weighted = weighted.add(pointOf(r.totalScore()).multiply(credit));
    }
    return creditSum.signum() == 0 ? null : weighted.divide(creditSum, 2, RoundingMode.HALF_UP);
}""")
p("同时统计总学分、已获学分（总评≥60 的学分之和）、不及格科目数，并以折线图展示各学期绩点趋势；"
  "管理员端成绩总览支持学期/学院/班级/课程/学号姓名五维组合过滤与分页浏览。")
h3("4.3.4 业务功能模块3：用户与基础数据管理")
p("用户管理采用“用户表 + 角色档案表”结构：创建学生时联动校验学号唯一性、班级存在性并自动派生所属学院与入学年份；"
  "创建教师时校验工号唯一性与所属学院。删除操作实施业务完整性保护：存在教学任务的教师不可删除，"
  "系统至少保留一名可用管理员，删除学生时级联删除其成绩记录。基础数据（学院/专业/班级/课程/学期）管理"
  "同样带级联删除保护：学院下存在专业、专业下存在班级、班级下存在学生、课程/学期存在开课记录时均拒绝删除，"
  "保证教学数据完整。")
h3("4.3.5 业务功能模块4：统计分析与可视化")
p("仪表盘与统计模块由后端聚合、前端 ECharts 渲染。后端 DashboardService 统计各类计数、"
  "各学院学生分布与当前学期已发布成绩的分数段分布；教师统计模块计算平均分、最值、及格率、优秀率与分布直方图。"
  "前端初始化图表的典型代码如下：")
code("""const chart = echarts.init(el)
chart.setOption({
  tooltip: { trigger: 'axis' },
  xAxis: { type: 'category', data: dist.map(d => d.range) },
  yAxis: { type: 'value', name: '人次' },
  series: [{ type: 'bar', barWidth: '45%',
    itemStyle: { borderRadius: [4, 4, 0, 0] },
    data: dist.map(d => ({ value: d.count,
      itemStyle: d.range === '<60' ? { color: '#f56c6c' } : { color: '#409eff' } })) }]
})
window.addEventListener('resize', () => chart.resize())""")
h3("4.3.6 业务功能模块5：补考/重修成绩管理")
p("补考/重修模块在成绩发布后开放：教师对正考总评不及格的学生录入补考成绩，补考仍不及格的可录入重修成绩。"
  "后端对补考/重修独立存储（不覆盖正考成绩），读取时按“重修 > 补考 > 正考总评”的优先级折算有效总评，"
  "补考及格者按 60 分记载，核心代码如下：")
code("""/** 有效总评：重修 > 补考（及格按 60 分记载）> 正考总评 */
public static BigDecimal effectiveScore(Score sc) {
    if (sc == null) return null;
    if (sc.getRetakeScore() != null) return sc.getRetakeScore();   // 重修按实际分数
    if (sc.getMakeupScore() != null && sc.getTotalScore() != null
            && sc.getTotalScore().doubleValue() < 60) {
        return sc.getMakeupScore().doubleValue() >= 60
                ? new BigDecimal("60") : sc.getMakeupScore();      // 补考及格按 60 记载
    }
    return sc.getTotalScore();
}

@Transactional
public void saveMakeupScores(Long teachingId, MakeupScoreSaveRequest req) {
    Teaching teaching = mustOwn(teachingId);
    if (!"PUBLISHED".equals(teaching.getStatus()))
        throw new BizException("成绩发布后才能录入补考/重修成绩");
    Map<Long, Score> existing = scoreRepository
        .findByTeachingIdAndStudentIdIn(teachingId, studentIds).stream()
        .collect(Collectors.toMap(Score::getStudentId, Function.identity()));
    for (MakeupScoreItemRequest item : req.scores()) {
        Score score = existing.get(item.studentId());
        if (score == null)
            throw new BizException("该教学班存在未录入正考成绩的学生");
        if (score.getTotalScore() == null || score.getTotalScore().doubleValue() >= 60)
            throw new BizException("正考总评及格的学生不需要补考/重修");
        checkRange(item.makeupScore(), "补考成绩");                // 0-100 校验
        checkRange(item.retakeScore(), "重修成绩");
        if (item.makeupScore() != null && item.makeupScore().doubleValue() >= 60
                && item.retakeScore() != null)
            throw new BizException("补考已及格的学生不需要重修");
        score.setMakeupScore(item.makeupScore());                  // 独立两列存储
        score.setRetakeScore(item.retakeScore());
        score.setUpdatedAt(LocalDateTime.now());
    }
    scoreRepository.saveAll(existing.values());
}""")
p("学生端成绩查询统一调用 effectiveScore() 折算有效总评，课程绩点、平均绩点、已获学分与不及格科目数均按"
  "有效总评计算，并对通过补考/重修获得的成绩附加“补考/重修”标签，便于教师与学生追溯成绩来源。"
  "前端教师录入页在已发布状态下对不及格学生动态开放补考、重修两列输入框（补考及格后自动禁用重修列），"
  "学生成绩页增加补考/重修两列与彩色标签展示。")

# ==================== 五、系统测试 ====================
h1("五 系统测试")
h2("5.1 测试环境")
table(
    ["项目", "说明"],
    [
        ["浏览器", "Microsoft Edge 132（Chrome 内核）、Playwright 自动化（本机 Edge 驱动）"],
        ["后端环境", "OpenJDK 25 + Spring Boot 4.2.1 + H2 2.6（MySQL 兼容模式），端口 18080"],
        ["前端环境", "Node 24 + Vite 开发服务器，端口 5173，/api 代理至后端"],
        ["数据规模", "475 个用户（455 学生/19 教师/1 管理员）、159 条开课、5180 条成绩"],
        ["容器环境", "Docker Compose（mysql:8.4 + 后端 + 前端），配置文件语法校验通过"],
    ],
    widths=[3, 12],
)
h2("5.2 功能测试用例及结果")
table(
    ["编号", "模块", "测试操作", "预期结果", "结果"],
    [
        ["01", "登录", "管理员 admin/admin123 登录", "登录成功，跳转仪表盘", "通过"],
        ["02", "登录", "错误密码登录", "提示“用户名或密码错误”", "通过"],
        ["03", "权限", "学生令牌访问 /api/admin/stats", "返回 403 无权限", "通过"],
        ["04", "权限", "无令牌访问受保护接口", "返回 401 未登录", "通过"],
        ["05", "用户管理", "新增学生（学号/班级必填校验）", "成功入库，自动派生学院与年级", "通过"],
        ["06", "用户管理", "删除有教学任务的教师", "提示不可删除", "通过"],
        ["07", "用户管理", "重置密码后使用新密码登录", "登录成功", "通过"],
        ["08", "成绩录入", "录入 5 名学生平时/实验/期末成绩并保存", "保存成功，总评按权重自动折算", "通过"],
        ["09", "成绩录入", "成绩输入 101 分", "提示“成绩必须在 0-100 之间”", "通过"],
        ["10", "发布流程", "未录完全班成绩直接发布", "提示“还有 N 名学生未录入成绩”", "通过"],
        ["11", "发布流程", "提交→发布完整流程", "状态流转正确，学生端可见", "通过"],
        ["12", "学生查询", "李华(2023010101)查询成绩单", "11 门课、总绩点 3.82 计算正确", "通过"],
        ["13", "补考重修查询", "王芳(2023010102)查询成绩单", "数据结构显示补考 40.3/重修 81.1，总评 81.1 带“重修”标签，绩点按重修成绩计算", "通过"],
        ["14", "补考录入", "对已发布教学班不及格学生录入补考 65.5", "保存成功，学生端总评显示 60 并带“补考”标签", "通过"],
        ["15", "补考校验", "对正考及格学生录入补考成绩", "提示“正考总评及格的学生不需要补考/重修”", "通过"],
        ["16", "重修录入", "补考不及格学生录入重修 75.5", "学生端总评显示 75.5 并带“重修”标签", "通过"],
        ["17", "状态校验", "录入中状态教学班调用补考/重修接口", "提示“成绩发布后才能录入补考/重修成绩”", "通过"],
        ["18", "绩点校验", "手工按公式复核 GPA 与课程绩点", "全部一致", "通过"],
        ["19", "统计", "教师查看数据结构(计科2301)统计", "35 人分布直方图、及格率正确", "通过"],
        ["20", "排课", "同课程同班同学期重复开课", "提示“该课程在此学期已对该班级开课”", "通过"],
        ["21", "响应式", "390px 移动视口打开学生成绩页", "侧栏变抽屉菜单，布局正常", "通过"],
    ],
    widths=[1.2, 2, 5.6, 4.6, 1.6],
    font_size=10,
)
h2("5.3 性能与兼容性测试（如有）")
p("（1）性能：在 5180 条成绩数据规模下实测，登录接口响应 <100ms，成绩总览分页查询（每页 10 条、"
  "多条件组合）响应 <300ms，学生成绩单与绩点统计 <200ms，仪表盘聚合统计 <500ms，均满足 1 秒内响应的性能指标；"
  "开发环境 H2 启动并装载全量测试数据约 4 秒。")
p("（2）兼容性：系统基于 Chrome 内核（Edge/Chrome）测试通过；桌面端（1920×1080）与移动端（390×844）"
  "两种视口下布局、抽屉菜单、表格滚动均正常；通过 Playwright 自动化脚本完成三角色 16 张运行截图（见附录3），"
  "全流程无脚本报错。")

# ==================== 六、部署与运行说明 ====================
h1("六 部署与运行说明")
h2("6.1 部署步骤")
p("系统使用 Docker Compose 一键编排部署，具体步骤如下：")
p("（1）安装 Docker Desktop（Windows）并启动 Docker 引擎；", indent=False)
p("（2）获取源码（git clone 或解压提交包）并进入项目根目录；", indent=False)
p("（3）执行一键构建与启动命令：", indent=False)
code("""docker compose up -d --build""")
p("（4）等待构建完成（首次构建需下载基础镜像与依赖，约 5-10 分钟）。MySQL 容器首次启动时自动执行 "
  "sql/01_schema.sql（建表）与 sql/02_data.sql（全量测试数据）初始化脚本；", indent=False)
p("（5）浏览器访问 http://localhost 即可使用系统（后端接口映射至宿主机 18080 端口）。", indent=False)
p("部署架构说明：前端镜像为多阶段构建（node:20 构建 → nginx:1.27 托管），Nginx 将 /api 请求反向代理至 "
  "backend 容器；后端镜像为多阶段构建（maven:3.9-temurin-21 构建 → temurin-21-jre 运行），"
  "构建阶段使用阿里云 Maven 镜像加速；MySQL 8.4 开启 utf8mb4 并配置健康检查，后端依赖其就绪后才启动。")
h2("6.2 系统运行环境要求与访问方式")
table(
    ["运行方式", "环境要求", "访问地址"],
    [
        ["Docker 部署", "Docker Desktop / docker + compose（8GB 内存以上）", "前端 http://localhost；接口 http://localhost:18080/api"],
        ["本地开发", "JDK 17+、Maven 3.9+、Node 20+；后端 dev 配置免装数据库", "后端 http://localhost:8080/api；前端 http://localhost:5173"],
    ],
    widths=[2.5, 6.5, 6],
)
p("演示账号（教师/学生默认密码 123456，管理员 admin123）：")
table(
    ["账号", "密码", "角色", "演示场景"],
    [
        ["admin", "admin123", "管理员", "仪表盘统计、用户管理、排课管理、成绩总览"],
        ["T2023001", "123456", "教师·陈志强", "“操作系统-计科2301”为录入中状态，可现场演示录入→提交→发布全流程"],
        ["2023010101", "123456", "学生·李华", "学霸示例：11 门课、总绩点 3.82"],
        ["2023010102", "123456", "学生·王芳", "补考/重修示例：数据结构正考 39 分 → 补考 40.3 仍不及格 → 重修 81.1 通过"],
    ],
    widths=[3, 2.5, 3.5, 6],
)

# ==================== 七、总结与展望 ====================
h1("七 总结与展望")
h2("7.1 项目总结")
p("本次课程设计完成了“大学成绩管理系统”的设计与实现，对照题目要求逐项完成：")
p("（1）技术栈：按要求使用 Spring Boot 4 + Vue 3 完成开发，后端为 Spring Boot 4.2.1（Spring Framework 7）、"
  "Spring Data JPA、Spring Security 7 + JWT，前端为 Vue 3.5 + Vite + Element Plus + Pinia + ECharts；")
p("（2）教学场景适配：覆盖高校教学管理中“学院—专业—班级—学生”组织体系与“课程—学期—教师—班级”排课体系，"
  "实现三角色的完整业务闭环（管理、录入发布、查询统计），含成绩构成权重、绩点映射、GPA 加权、挂科认定以及补考/重修"
  "成绩管理（补考及格按 60 分记载、重修按实际分数记载、有效成绩优先级折算）等高校成绩管理典型规则；")
p("（3）测试数据：通过确定性生成脚本构建 5 学院/9 专业/13 班级/28 课程/19 教师/455 学生/159 开课/5180 成绩的"
  "全量业务数据，覆盖学霸、挂科、多学期等演示场景；")
p("（4）交互设计：遵循 Element Plus 设计规范，含二次确认、表单校验、状态标签、红色挂科高亮等反馈设计，"
  "并实现 768px 断点的响应式布局（移动端抽屉菜单、栅格自适应）；")
p("（5）交付要求：源代码已上传 GitHub（公开仓库），提供 Docker Compose 一键部署脚本，"
  "提交包含源码压缩包（不含 target/node_modules）、建表与测试数据 SQL、设计报告与本 AI 使用说明。")
h2("7.2 遇到的问题及解决方法")
p("（1）JDK 23+ 默认关闭注解处理导致 Lombok 失效：使用 JDK 25 构建时实体类 getter/setter 未生成、编译报"
  "“找不到符号”。解决：在 pom.xml 的 maven-compiler-plugin 中显式增加 -proc:full 编译参数，"
  "并在 Docker 构建镜像中保持 JDK 21 基线；")
p("（2）Spring Boot 4 默认升级 Jackson 3：Spring Boot 4 不再通过 web 起步依赖传递 jackson-databind 2.x，"
  "直接注入 ObjectMapper 导致编译失败。解决：安全异常响应改为手写 JSON 字符串输出，避免引入多余依赖，"
  "同时深入理解了 Spring Boot 4 与 3.x 的差异；")
p("（3）依赖下载缓慢：Maven Central 与 npm 官方源在校园网络环境下较慢。解决：Maven 配置阿里云镜像"
  "（settings.xml，Docker 构建镜像内同样生效）、npm 配置 npmmirror 镜像；")
p("（4）本地无 MySQL/Docker 环境的开发验证：使用 H2 数据库的 MySQL 兼容模式作为 dev 配置，"
  "建表与测试数据脚本保持双库兼容（避免反引号、ENGINE 等方言），实现本地一键启动与生产 MySQL 部署"
  "共用同一套 SQL 脚本；")
p("（5）GitHub 直连下载不稳定：安装 gh CLI 时直连超时，参照此前经验使用 gh-proxy 前缀并采用 8 路 Range "
  "分块并行下载后合并，顺利安装并完成仓库推送；")
p("（6）报告模板为 WPS 混淆格式：模板 docx 的内容以 base64+zlib 混淆存储，无法直接解析。解决：通过 WPS COM "
  "接口读取模板结构后，用 python-docx 按模板章节结构重新生成报告，最后再用 WPS COM 更新目录域。")
h2("7.3 系统不足与改进方向")
p("（1）成绩导入导出：目前成绩录入为手工逐条输入，可增加 Excel 批量导入/导出功能，减少教师录入工作量；")
p("（2）成绩构成灵活性：目前课程总评统一按“平时+实验+期末”三项加权，可扩展为按课程自定义考核项目与占比"
  "（如课程设计、上机测验、答辩等）；补考/重修目前为百分制成绩，可进一步扩展补考报名、缴费、重修选课等教务环节；")
p("（3）通知与预警：可增加成绩发布后的站内信/邮件通知，以及学业预警（多门挂科自动提醒辅导员）；")
p("（4）性能与缓存：数据量增大后可引入 Redis 缓存热点数据、数据库读写分离；统计查询可下沉为 SQL 聚合；")
p("（5）权限粒度：当前为角色级 URL 权限，可细化为菜单/按钮级权限与数据权限（如辅导员仅管理本班）。")

# ==================== 附录 ====================
h1("附录1：主要源代码目录结构")
code("""GradeManagement/
├── backend/                          # Spring Boot 4 后端
│   ├── pom.xml                       # 依赖管理（Boot 4.2.1 / jjwt / lombok）
│   ├── Dockerfile                    # 多阶段镜像构建
│   └── src/main/
│       ├── java/com/jxust/grade/
│       │   ├── GradeManagementApplication.java
│       │   ├── common/               # Result 统一响应 / 全局异常 / 业务异常
│       │   ├── config/SecurityConfig.java
│       │   ├── security/             # JwtUtil / JwtAuthFilter / CurrentUser
│       │   ├── entity/               # 10 个 JPA 实体
│       │   ├── repo/                 # 10 个 Repository 接口
│       │   ├── dto/                  # 请求/视图记录对象（record）
│       │   ├── service/              # Auth/UserManage/Teaching/Score/Dashboard
│       │   └── controller/           # Auth/Common/Admin*/Teacher/Student
│       └── resources/                # application.yml + dev 配置 + schema/data.sql
├── frontend/                         # Vue 3 前端
│   ├── vite.config.js                # /api 代理
│   ├── Dockerfile + nginx.conf
│   └── src/
│       ├── api/                      # axios 封装与接口定义
│       ├── router/                   # 路由与登录/角色守卫
│       ├── store/user.js             # Pinia 登录态
│       ├── layout/Layout.vue         # 响应式主框架
│       └── views/                    # login / admin×7 / teacher×3 / student×2 / profile
├── sql/                              # 01_schema.sql + 02_data.sql + 03_makeup_update.sql（补考/重修回填）
├── docker-compose.yml                # mysql + backend + frontend
├── tools/                            # gen_data.py 数据生成（含补考/重修）/ shots.py 截图
└── README.md""")

h1("附录2：数据库建表SQL脚本")
code("""-- 学院表
CREATE TABLE college (
  id BIGINT NOT NULL AUTO_INCREMENT,
  name VARCHAR(64) NOT NULL,
  dean VARCHAR(32),
  PRIMARY KEY (id),
  CONSTRAINT uk_college_name UNIQUE (name)
);
-- 专业表
CREATE TABLE major (
  id BIGINT NOT NULL AUTO_INCREMENT,
  name VARCHAR(64) NOT NULL,
  college_id BIGINT NOT NULL,
  PRIMARY KEY (id)
);
-- 班级表
CREATE TABLE clazz (
  id BIGINT NOT NULL AUTO_INCREMENT,
  name VARCHAR(64) NOT NULL,
  major_id BIGINT NOT NULL,
  grade_year INT NOT NULL,
  counselor VARCHAR(32),
  PRIMARY KEY (id),
  CONSTRAINT uk_clazz_name UNIQUE (name)
);
-- 系统用户表
CREATE TABLE sys_user (
  id BIGINT NOT NULL AUTO_INCREMENT,
  username VARCHAR(64) NOT NULL,
  password VARCHAR(100) NOT NULL,
  real_name VARCHAR(64) NOT NULL,
  role VARCHAR(16) NOT NULL,
  college_id BIGINT,
  phone VARCHAR(20), email VARCHAR(64),
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  CONSTRAINT uk_user_username UNIQUE (username)
);
-- 教师档案表
CREATE TABLE teacher (
  id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL, teacher_no VARCHAR(32) NOT NULL,
  title VARCHAR(32),
  PRIMARY KEY (id),
  CONSTRAINT uk_teacher_no UNIQUE (teacher_no),
  CONSTRAINT uk_teacher_user UNIQUE (user_id)
);
-- 学生档案表
CREATE TABLE student (
  id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL, student_no VARCHAR(32) NOT NULL,
  clazz_id BIGINT NOT NULL, gender VARCHAR(8), enroll_year INT NOT NULL,
  PRIMARY KEY (id),
  CONSTRAINT uk_student_no UNIQUE (student_no),
  CONSTRAINT uk_student_user UNIQUE (user_id)
);
-- 课程表
CREATE TABLE course (
  id BIGINT NOT NULL AUTO_INCREMENT,
  code VARCHAR(32) NOT NULL, name VARCHAR(64) NOT NULL,
  credit DECIMAL(4,1) NOT NULL, hours INT NOT NULL,
  course_type VARCHAR(16) NOT NULL DEFAULT '必修',
  exam_type VARCHAR(8) NOT NULL DEFAULT '考试',
  college_id BIGINT NOT NULL,
  PRIMARY KEY (id),
  CONSTRAINT uk_course_code UNIQUE (code)
);
-- 学期表
CREATE TABLE semester (
  id BIGINT NOT NULL AUTO_INCREMENT,
  name VARCHAR(32) NOT NULL,
  start_date DATE, end_date DATE,
  is_current BOOLEAN NOT NULL DEFAULT FALSE,
  PRIMARY KEY (id),
  CONSTRAINT uk_semester_name UNIQUE (name)
);
-- 教学任务（开课）表
CREATE TABLE teaching (
  id BIGINT NOT NULL AUTO_INCREMENT,
  course_id BIGINT NOT NULL, teacher_id BIGINT NOT NULL,
  clazz_id BIGINT NOT NULL, semester_id BIGINT NOT NULL,
  usual_weight DECIMAL(3,2) NOT NULL DEFAULT 0.20,
  exp_weight DECIMAL(3,2) NOT NULL DEFAULT 0.20,
  final_weight DECIMAL(3,2) NOT NULL DEFAULT 0.60,
  status VARCHAR(16) NOT NULL DEFAULT 'OPEN',
  PRIMARY KEY (id),
  CONSTRAINT uk_teaching UNIQUE (course_id, clazz_id, semester_id)
);
-- 成绩表
CREATE TABLE score (
  id BIGINT NOT NULL AUTO_INCREMENT,
  teaching_id BIGINT NOT NULL, student_id BIGINT NOT NULL,
  usual_score DECIMAL(5,1), exp_score DECIMAL(5,1),
  final_score DECIMAL(5,1), total_score DECIMAL(5,1),
  makeup_score DECIMAL(5,1), retake_score DECIMAL(5,1),
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  CONSTRAINT uk_score UNIQUE (teaching_id, student_id)
);""")
p("注：完整测试数据脚本见 sql/02_data.sql（约 5000 条记录，因篇幅此处省略）。")

h1("附录3：系统运行截图")
img(os.path.join(SHOTS, "01_登录页.png"), "图1 登录页（含三角色演示账号一键填充）")
img(os.path.join(SHOTS, "02_管理员仪表盘.png"), "图2 管理员仪表盘（统计卡片 + 学院分布饼图 + 成绩分布柱状图）")
img(os.path.join(SHOTS, "03_管理员用户管理.png"), "图3 管理员-用户管理（学生列表、搜索、分页）")
img(os.path.join(SHOTS, "04_管理员学院专业班级.png"), "图4 管理员-学院/专业/班级管理")
img(os.path.join(SHOTS, "05_管理员课程管理.png"), "图5 管理员-课程管理")
img(os.path.join(SHOTS, "06_管理员开课管理.png"), "图6 管理员-开课管理（排课、权重、状态、进度）")
img(os.path.join(SHOTS, "07_管理员成绩总览.png"), "图7 管理员-成绩总览（多条件过滤 + 分页）")
img(os.path.join(SHOTS, "08_教师我的课程.png"), "图8 教师-我的课程（陈志强：6 个教学任务）")
img(os.path.join(SHOTS, "09_教师成绩录入.png"), "图9 教师-成绩录入（演示录入 5 名学生成绩，总评实时折算）")
img(os.path.join(SHOTS, "10_教师成绩统计.png"), "图10 教师-成绩统计分析（数据结构-计科2301，35 人分布）")
img(os.path.join(SHOTS, "11_学生我的成绩.png"), "图11 学生-我的成绩（李华：总绩点 3.82 + 绩点趋势图）")
img(os.path.join(SHOTS, "12_学生我的课表.png"), "图12 学生-我的课表")
img(os.path.join(SHOTS, "13_学生补考重修成绩单.png"), "图13 学生-补考/重修成绩单（王芳：数据结构补考 40.3 仍不及格 → 重修 81.1 通过，带“重修”标签）")
img(os.path.join(SHOTS, "14_移动端学生成绩.png"), "图14 移动端响应式-学生成绩页（390px 视口）")
img(os.path.join(SHOTS, "15_移动端抽屉菜单.png"), "图15 移动端响应式-抽屉导航菜单")
img(os.path.join(SHOTS, "16_教师补考重修录入.png"), "图16 教师-补考/重修成绩录入（已发布教学班，仅不及格学生可录，补考及格后重修列自动禁用）")

h1("附录4：AI 辅助使用说明（摘要）")
p("本项目使用 Anthropic 公司的 AI 编程助手 Claude Code（Claude 模型）辅助完成，包括：需求与数据库建模讨论、"
  "代码生成与调试（JDK 25 编译参数、Spring Boot 4 变更适配）、测试数据脚本编写、Docker 配置、"
  "报告撰写与系统自动化截图。所有生成代码均经过人工审查、编译验证与端到端运行测试。"
  "详细的 AI 使用说明与对话记录见随附材料《AI使用说明与对话记录.md》。")

# ==================== 保存 ====================
doc.save(OUT_PATH)
print("报告已生成:", OUT_PATH)
