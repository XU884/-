# -*- coding: utf-8 -*-
"""生成报告用图：系统架构图 arch.svg 与 E-R 图 er.svg（字体放大，打印清晰；随后用 Edge 无头渲染为 PNG）"""

import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "report_assets")
os.makedirs(OUT, exist_ok=True)

SVG_HDR = '<svg xmlns="http://www.w3.org/2000/svg" font-family="Microsoft YaHei, SimHei, sans-serif" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
SVG_FTR = "</svg>"


def box(x, y, w, title, lines, fill="#eef4ff", title_fill="#409eff", fs=16):
    """绘制实体框，高度按行数自动计算，返回框高"""
    lh, title_h = 22, 34
    h = title_h + 14 + len(lines) * lh + 18
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#b3c6e8" stroke-width="1.4"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{title_h}" rx="8" fill="{title_fill}"/>',
         f'<rect x="{x}" y="{y+title_h-8}" width="{w}" height="8" fill="{title_fill}"/>',
         f'<text x="{x+w/2}" y="{y+23}" text-anchor="middle" fill="#fff" font-size="{fs+2}" font-weight="bold">{title}</text>']
    for i, ln in enumerate(lines):
        s.append(f'<text x="{x+12}" y="{y+title_h+18+i*lh}" fill="#333" font-size="{fs}">{ln}</text>')
    return "".join(s), h


def arrow(x1, y1, x2, y2, label="", lx=0, ly=0, color="#666"):
    s = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.6" '
         f'marker-end="url(#arrow)"/>']
    if label:
        s.append(f'<text x="{(x1+x2)/2+lx}" y="{(y1+y2)/2+ly}" fill="#c0392b" font-size="15" '
                 f'font-weight="bold" text-anchor="middle">{label}</text>')
    return "".join(s)


def pline(points, label="", lx=0, ly=0):
    s = [f'<polyline points="{" ".join(f"{x},{y}" for x, y in points)}" fill="none" stroke="#666" '
         f'stroke-width="1.6" marker-end="url(#arrow)"/>']
    if label:
        mx, my = points[len(points) // 2]
        s.append(f'<text x="{mx+lx}" y="{my+ly}" fill="#c0392b" font-size="15" font-weight="bold">{label}</text>')
    return "".join(s)


DEFS = '<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto">' \
       '<path d="M0,0 L9,4.5 L0,9 z" fill="#666"/></marker></defs>'

# ==================== 系统架构图 ====================
W, H = 1200, 720
p = [SVG_HDR.format(w=W, h=H), DEFS, '<rect width="1200" height="720" fill="#f8fafd"/>',
     '<text x="600" y="42" text-anchor="middle" font-size="24" font-weight="bold" fill="#1f2d3d">大学成绩管理系统总体架构</text>']

b1, h1 = box(400, 90, 400, "浏览器（PC / 移动端）",
             ["Vue 3 单页应用 · Element Plus UI", "JWT 令牌 · Axios 请求拦截器"],
             "#e8f7ee", "#67c23a", 15)
p.append(b1)
b2, h2 = box(350, 250, 500, "Nginx 容器（前端服务）",
             ["静态资源托管 dist/ · gzip 压缩", "/api 反向代理到后端 · SPA 路由回退"],
             "#fdf6ec", "#e6a23c", 15)
p.append(b2)
b3, h3 = box(50, 460, 580, "Spring Boot 4.2 后端容器",
             ["表现层 Controller：/api/auth  /api/admin  /api/teacher  /api/student",
              "Spring Security 7 过滤链：JWT 认证 + 角色授权（ADMIN/TEACHER/STUDENT）",
              "业务层 Service：成绩折算 · 绩点 GPA · 统计聚合 · 状态流转",
              "持久层 Spring Data JPA：实体映射 · 分页 / 条件查询"],
             "#eef4ff", "#409eff", 15)
p.append(b3)
b4, h4 = box(700, 460, 450, "MySQL 8.4 容器",
             ["10 张业务表（学院/专业/班级/课程/",
              "学期/用户/教师/学生/开课/成绩）",
              "首次启动自动执行 sql/ 建表与",
              "测试数据脚本（5180 条成绩）"],
             "#fdeef2", "#f56c6c", 15)
p.append(b4)
p.append(arrow(600, 90 + h1, 600, 250, "HTTPS 请求"))
p.append(arrow(600, 250 + h2, 460, 460, "/api 反向代理"))
p.append(arrow(550, 460 + h3 // 2, 700, 460 + h4 // 2, "JDBC (HikariCP)"))
p.append('<text x="50" y="700" fill="#7f8c9b" font-size="15">'
         '开发构建：Maven（阿里云镜像加速）+ JDK 17+　｜　Vite 构建前端静态资源　｜　'
         'docker-compose 一键编排三个容器（mysql + backend + frontend）</text>')
p.append(SVG_FTR)
with open(os.path.join(OUT, "arch.svg"), "w", encoding="utf-8") as f:
    f.write("".join(p))
print("arch.svg written")

# ==================== E-R 图 ====================
W, H = 1240, 880
p = [SVG_HDR.format(w=W, h=H), DEFS, '<rect width="1240" height="880" fill="#f8fafd"/>',
     '<text x="620" y="42" text-anchor="middle" font-size="24" font-weight="bold" fill="#1f2d3d">系统 E-R 图（核心实体关系）</text>']

CW = 240
positions = {}

def entity(name, x, y, lines):
    b, h = box(x, y, CW, name, lines, fs=15)
    p.append(b)
    positions[name] = (x, y, CW, h)
    return h

entity("college", 30, 90, ["id PK", "name 名称", "dean 院长"])
entity("major", 290, 90, ["id PK", "name 专业名称", "college_id FK"])
entity("clazz", 550, 90, ["id PK", "name 班级名称", "major_id FK", "grade_year 年级"])
entity("semester", 810, 90, ["id PK", "name 学期", "is_current 当前"])
entity("sys_user", 30, 360, ["id PK", "username 用户名", "password 密码", "real_name 姓名", "role 角色"])
entity("teacher", 290, 360, ["id PK", "user_id FK", "teacher_no 工号", "title 职称"])
entity("course", 550, 360, ["id PK", "code 编号", "name 名称", "credit 学分", "college_id FK"])
entity("student", 810, 360, ["id PK", "user_id FK", "student_no 学号", "clazz_id FK", "gender 性别"])
entity("teaching", 430, 660, ["id PK", "course_id FK", "teacher_id FK", "clazz_id FK", "semester_id FK", "status 状态"])
entity("score", 830, 660, ["id PK", "teaching_id FK", "student_id FK", "usual_score 平时", "final_score 期末"])

def cx(name): x, y, w, h = positions[name]; return x + w // 2, y + h // 2
def right(name): x, y, w, h = positions[name]; return x + w, y + h // 2
def left(name): x, y, w, h = positions[name]; return x, y + h // 2
def top(name): x, y, w, h = positions[name]; return x + w // 2, y
def bottom(name): x, y, w, h = positions[name]; return x + w // 2, y + h

p.append(arrow(*right("college"), *left("major"), "1:N"))
p.append(arrow(*right("major"), *left("clazz"), "1:N"))
p.append(arrow(*bottom("clazz"), *top("student"), "1:N"))
p.append(pline([(930, 90 + positions["semester"][3] // 2), (930, 640), (670, 640)], "1:N", 0, -8))
p.append(arrow(*bottom("course"), *top("teaching"), "1:N"))
p.append(arrow(*bottom("teacher"), *top("teaching"), "1:N"))
p.append(arrow(*right("sys_user"), *left("teacher"), "1:1"))
p.append(pline([bottom("sys_user"), (150, 560), (930, 560), top("student")], "1:1", 0, -8))
p.append(arrow(*bottom("student"), *top("score"), "1:N"))
p.append(arrow(*right("teaching"), *left("score"), "1:N"))
p.append(SVG_FTR)
with open(os.path.join(OUT, "er.svg"), "w", encoding="utf-8") as f:
    f.write("".join(p))
print("er.svg written")
