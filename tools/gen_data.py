# -*- coding: utf-8 -*-
"""
生成 sql/02_data.sql —— 全量测试数据
覆盖：5 个学院、9 个专业、13 个班级、28 门课程、2 个学期、
19 名教师、455 名学生、约 160 条开课记录、约 4500 条成绩记录。
数据完全确定性（crc32 种子），重新运行结果一致。
用法：python tools/gen_data.py
"""
import json
import os
import random
import zlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRETS = json.load(open(os.path.join(BASE, "tools", "secrets.json"), encoding="utf-8"))
HASH_123456 = SECRETS["hash123456"]
HASH_ADMIN = SECRETS["hashAdmin"]

# ---------------- 基础数据 ----------------
COLLEGES = [
    (1, "计算机与人工智能学院", "张伟民"),
    (2, "经济管理学院", "刘建国"),
    (3, "外国语学院", "陈晓梅"),
    (4, "数理学院", "王志远"),
    (5, "通识教育学院", "李雅琴"),
]
MAJORS = [
    (1, "计算机科学与技术", 1),
    (2, "软件工程", 1),
    (3, "数据科学与大数据技术", 1),
    (4, "人工智能", 1),
    (5, "会计学", 2),
    (6, "工商管理", 2),
    (7, "英语", 3),
    (8, "日语", 3),
    (9, "数学与应用数学", 4),
]
CLASSES = [
    (1, "计科2301", 1, 2023, "刘晓燕"),
    (2, "计科2302", 1, 2023, "陈曦"),
    (3, "软工2301", 2, 2023, "王丽"),
    (4, "软工2302", 2, 2023, "张婷"),
    (5, "大数据2301", 3, 2023, "李娜"),
    (6, "人工智能2301", 4, 2023, "赵静"),
    (7, "会计2301", 5, 2023, "周琳"),
    (8, "工商2301", 6, 2023, "吴敏"),
    (9, "英语2301", 7, 2023, "郑芳"),
    (10, "日语2301", 8, 2023, "孙雪"),
    (11, "数学2301", 9, 2023, "冯丽"),
    (12, "计科2401", 1, 2024, "许慧"),
    (13, "英语2401", 7, 2024, "何珊"),
]
# id, code, name, credit, hours, type, exam, college
COURSES = [
    (1, "C001", "数据结构", 4.0, 64, "必修", "考试", 1),
    (2, "C002", "操作系统", 4.0, 64, "必修", "考试", 1),
    (3, "C003", "计算机组成原理", 3.5, 56, "必修", "考试", 1),
    (4, "C004", "数据库系统概论", 3.5, 56, "必修", "考试", 1),
    (5, "C005", "计算机网络", 3.5, 56, "必修", "考试", 1),
    (6, "C006", "Java程序设计", 3.5, 56, "必修", "考试", 1),
    (7, "C007", "离散数学", 3.0, 48, "必修", "考试", 1),
    (8, "C008", "人工智能导论", 2.0, 32, "选修", "考查", 1),
    (9, "C009", "大数据技术基础", 3.0, 48, "必修", "考查", 1),
    (10, "C010", "软件工程", 3.0, 48, "必修", "考试", 1),
    (11, "M001", "高等数学A(上)", 5.0, 80, "必修", "考试", 4),
    (12, "M002", "高等数学A(下)", 5.0, 80, "必修", "考试", 4),
    (13, "M003", "线性代数", 2.5, 40, "必修", "考试", 4),
    (14, "M004", "概率论与数理统计", 3.0, 48, "必修", "考试", 4),
    (15, "M005", "大学物理", 4.0, 64, "必修", "考试", 4),
    (16, "M006", "数学分析", 5.0, 80, "必修", "考试", 4),
    (17, "M007", "高等代数", 4.0, 64, "必修", "考试", 4),
    (18, "F001", "大学英语I", 3.0, 48, "必修", "考试", 3),
    (19, "F002", "大学英语II", 3.0, 48, "必修", "考试", 3),
    (20, "F003", "综合英语", 4.0, 64, "必修", "考试", 3),
    (21, "F004", "日语精读", 4.0, 64, "必修", "考试", 3),
    (22, "E001", "管理学原理", 3.0, 48, "必修", "考试", 2),
    (23, "E002", "会计学原理", 3.5, 56, "必修", "考试", 2),
    (24, "E003", "微观经济学", 3.0, 48, "必修", "考试", 2),
    (25, "G001", "大学体育", 1.0, 32, "公共", "考查", 5),
    (26, "G002", "思想道德与法治", 3.0, 48, "公共", "考查", 5),
    (27, "G003", "中国近现代史纲要", 3.0, 48, "公共", "考查", 5),
    (28, "G004", "大学生心理健康", 1.0, 16, "公共", "考查", 5),
]
# id, 工号, 姓名, 职称, 学院
TEACHERS = [
    (1, "T2023001", "陈志强", "教授", 1),
    (2, "T2023002", "林晓峰", "副教授", 1),
    (3, "T2023003", "黄雅芝", "副教授", 1),
    (4, "T2023004", "罗海涛", "讲师", 1),
    (5, "T2023005", "郑宇航", "讲师", 1),
    (6, "T2023006", "宋佳颖", "助教", 1),
    (7, "T2023007", "杨国栋", "教授", 2),
    (8, "T2023008", "唐文静", "副教授", 2),
    (9, "T2023009", "韩立军", "讲师", 2),
    (10, "T2023010", "马思琪", "副教授", 3),
    (11, "T2023011", "邓玉兰", "讲师", 3),
    (12, "T2023012", "曹子昂", "讲师", 3),
    (13, "T2023013", "彭德海", "教授", 4),
    (14, "T2023014", "肖丽华", "副教授", 4),
    (15, "T2023015", "田立新", "讲师", 4),
    (16, "T2023016", "袁方", "讲师", 4),
    (17, "T2023017", "潘志远", "副教授", 5),
    (18, "T2023018", "于慧敏", "讲师", 5),
    (19, "T2023019", "蒋文明", "讲师", 5),
]
SEMESTERS = [
    (1, "2024-2025-2", "2025-02-23", "2025-07-06", 0),
    (2, "2025-2026-1", "2025-09-01", "2026-01-18", 1),
]

# 开课计划：class_id -> [(course_id, teacher_id, status, weights)]  per semester
SEM1 = 1  # 2024-2025-2（全部已发布）
SEM2 = 2  # 2025-2026-1（当前学期）
W_EXAM = (0.2, 0.2, 0.6)   # 考试课：平时+实验+期末
W_NOEXP = (0.4, 0.0, 0.6)  # 考查课（无实验）：平时+期末
W_PE = (0.5, 0.0, 0.5)     # 体育/心理：平时+期末
P, S, O = "PUBLISHED", "SUBMITTED", "OPEN"

PLAN_SEM1 = {
    1: [(1, 1, W_EXAM), (3, 2, W_EXAM), (7, 3, W_EXAM), (12, 14, W_EXAM), (15, 13, W_EXAM),
        (18, 10, W_EXAM), (25, 17, W_PE)],
    2: [(1, 2, W_EXAM), (3, 3, W_EXAM), (7, 4, W_EXAM), (12, 14, W_EXAM), (15, 16, W_EXAM),
        (18, 11, W_EXAM), (25, 18, W_PE)],
    3: [(1, 1, W_EXAM), (3, 5, W_EXAM), (7, 2, W_EXAM), (12, 15, W_EXAM), (15, 13, W_EXAM),
        (18, 10, W_EXAM), (25, 17, W_PE)],
    4: [(1, 4, W_EXAM), (3, 2, W_EXAM), (7, 5, W_EXAM), (12, 14, W_EXAM), (15, 16, W_EXAM),
        (18, 12, W_EXAM), (25, 18, W_PE)],
    5: [(1, 2, W_EXAM), (6, 4, W_EXAM), (7, 5, W_EXAM), (12, 14, W_EXAM), (15, 13, W_EXAM),
        (18, 11, W_EXAM), (25, 19, W_PE)],
    6: [(1, 3, W_EXAM), (6, 5, W_EXAM), (7, 2, W_EXAM), (12, 15, W_EXAM), (15, 16, W_EXAM),
        (18, 12, W_EXAM), (25, 17, W_PE)],
    7: [(23, 7, W_EXAM), (22, 8, W_EXAM), (12, 15, W_EXAM), (18, 10, W_EXAM),
        (25, 18, W_PE), (26, 17, W_NOEXP)],
    8: [(22, 7, W_EXAM), (24, 9, W_EXAM), (12, 14, W_EXAM), (18, 11, W_EXAM),
        (25, 19, W_PE), (26, 18, W_NOEXP)],
    9: [(20, 10, W_EXAM), (13, 15, W_EXAM), (25, 17, W_PE), (27, 18, W_NOEXP), (28, 19, W_PE)],
    10: [(21, 12, W_EXAM), (13, 14, W_EXAM), (25, 18, W_PE), (27, 17, W_NOEXP), (28, 19, W_PE)],
    11: [(16, 13, W_EXAM), (17, 14, W_EXAM), (15, 15, W_EXAM), (25, 19, W_PE), (27, 17, W_NOEXP)],
    12: [(12, 14, W_EXAM), (18, 12, W_EXAM), (26, 18, W_NOEXP), (25, 19, W_PE), (28, 17, W_PE)],
    13: [(20, 11, W_EXAM), (26, 17, W_NOEXP), (25, 18, W_PE), (28, 19, W_PE), (13, 15, W_EXAM)],
}
PLAN_SEM2 = {
    1: [(2, 1, W_EXAM, O), (5, 2, W_EXAM, P), (4, 3, W_EXAM, S), (10, 4, W_EXAM, O),
        (14, 14, W_EXAM, P), (19, 10, W_EXAM, P), (25, 17, W_PE, P)],
    2: [(2, 2, W_EXAM, P), (5, 3, W_EXAM, P), (4, 4, W_EXAM, O), (10, 5, W_EXAM, S),
        (14, 14, W_EXAM, P), (19, 11, W_EXAM, P), (25, 18, W_PE, P)],
    3: [(2, 1, W_EXAM, P), (5, 4, W_EXAM, P), (4, 2, W_EXAM, S), (10, 3, W_EXAM, O),
        (14, 15, W_EXAM, P), (19, 10, W_EXAM, P), (25, 17, W_PE, P)],
    4: [(2, 5, W_EXAM, P), (5, 2, W_EXAM, O), (4, 3, W_EXAM, S), (10, 1, W_EXAM, P),
        (14, 14, W_EXAM, P), (19, 12, W_EXAM, P), (25, 18, W_PE, P)],
    5: [(2, 2, W_EXAM, P), (5, 3, W_EXAM, O), (4, 4, W_EXAM, P), (9, 5, W_NOEXP, S),
        (14, 14, W_EXAM, P), (19, 11, W_EXAM, P), (25, 19, W_PE, P)],
    6: [(2, 3, W_EXAM, P), (5, 4, W_EXAM, P), (4, 2, W_EXAM, S), (8, 1, W_NOEXP, O),
        (14, 15, W_EXAM, P), (19, 12, W_EXAM, P), (25, 17, W_PE, P)],
    7: [(23, 7, W_EXAM, P), (24, 9, W_EXAM, P), (14, 15, W_EXAM, P), (19, 10, W_EXAM, S),
        (25, 18, W_PE, P), (26, 17, W_NOEXP, P)],
    8: [(22, 7, W_EXAM, P), (24, 8, W_EXAM, P), (14, 14, W_EXAM, P), (19, 11, W_EXAM, S),
        (25, 19, W_PE, P), (26, 18, W_NOEXP, P)],
    9: [(20, 10, W_EXAM, P), (27, 17, W_NOEXP, P), (13, 14, W_EXAM, S),
        (25, 18, W_PE, P), (28, 19, W_PE, O)],
    10: [(21, 12, W_EXAM, P), (27, 18, W_NOEXP, P), (13, 15, W_EXAM, S),
         (25, 19, W_PE, P), (28, 17, W_PE, O)],
    11: [(16, 13, W_EXAM, P), (17, 14, W_EXAM, P), (15, 15, W_EXAM, S),
         (27, 17, W_NOEXP, P), (25, 18, W_PE, P)],
    12: [(1, 2, W_EXAM, P), (7, 3, W_EXAM, P), (15, 13, W_EXAM, S), (19, 10, W_EXAM, P),
         (25, 17, W_PE, P), (26, 18, W_NOEXP, O)],
    13: [(20, 11, W_EXAM, P), (27, 17, W_NOEXP, P), (13, 14, W_EXAM, S),
         (25, 18, W_PE, P), (28, 19, W_PE, O)],
}
# 挂科安排：class_id -> {学期: 挂科课程id}（每班第 2 名偏科生挂 1 门）
FAIL_SEM1 = {1: 1, 2: 1, 3: 1, 4: 1, 5: 7, 6: 7, 7: 23, 8: 24, 9: 20, 10: 21, 11: 16, 12: 12, 13: 20}
FAIL_SEM2 = {1: 2, 2: 2, 3: 2, 4: 2, 5: 5, 6: 5, 7: 23, 8: 24, 9: 20, 10: 21, 11: 16, 12: 1, 13: 20}
# 难度修正：课程id -> 分数偏移
HARD = {11: -7, 12: -7, 16: -7, 15: -6, 7: -6, 2: -6, 1: -3, 3: -3, 13: -4,
        20: -2, 21: -2, 19: -2, 18: -2, 25: 8, 28: 8, 26: 4, 27: 4}
STUDENTS_PER_CLASS = 35

SURNAMES = "李王张刘陈杨赵黄周吴徐孙马朱胡郭何林罗郑梁谢宋唐许韩冯邓曹彭曾肖田董袁潘于蒋蔡余杜叶程苏魏吕丁任沈姚卢姜崔钟谭陆汪范金石廖贾夏韦傅方白邹孟熊秦邱江尹薛"
MALE_GIVEN = ["伟", "强", "磊", "军", "洋", "勇", "杰", "涛", "明", "超", "刚", "平", "辉", "健", "俊", "鑫",
              "浩然", "子轩", "宇轩", "梓豪", "天宇", "文博", "博文", "志强", "建华", "国栋", "晓峰", "海涛",
              "宇航", "立军", "子昂", "德海", "立新", "志远", "文明", "文静", "思远", "泽宇", "嘉豪", "睿"]
FEMALE_GIVEN = ["芳", "娜", "敏", "静", "丽", "艳", "娟", "霞", "婷", "雪", "琳", "慧", "颖", "燕", "红", "梅",
                "欣怡", "梓涵", "雨桐", "诗涵", "梦琪", "思颖", "雅芝", "思琪", "玉兰", "丽华", "佳颖", "慧敏",
                "晓梅", "婉婷", "思雨", "嘉欣", "一诺", "紫萱", "语嫣", "佳琪", "曼妮", "沛珊", "子萱", "若曦"]
GIVEN_BY_GENDER = {"男": MALE_GIVEN, "女": FEMALE_GIVEN}


def rng_of(*parts):
    return random.Random(zlib.crc32(":".join(map(str, parts)).encode("utf-8")))


def fmt(v):
    """数值转 SQL 字面量"""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'%s'" % v


def esc(s):
    return str(s).replace("'", "''")


# ---------------- 组装数据 ----------------
lines = []
lines.append("-- ============================================================")
lines.append("-- 大学成绩管理系统 测试数据（多学院/多专业/多班级/多课程全量记录）")
lines.append("-- 管理员：admin / admin123   教师：T2023001 / 123456   学生：2023010101 / 123456")
lines.append("-- ============================================================")
lines.append("")

# 学院
lines.append("-- 学院")
rows = [", ".join(fmt(x) for x in c) for c in COLLEGES]
lines.append("INSERT INTO college (id, name, dean) VALUES (%s);" % "),(".join(rows))
lines.append("")
# 专业
lines.append("-- 专业")
rows = [", ".join(fmt(x) for x in m) for m in MAJORS]
lines.append("INSERT INTO major (id, name, college_id) VALUES (%s);" % "),(".join(rows))
lines.append("")
# 班级
lines.append("-- 班级")
rows = [", ".join(fmt(x) for x in c) for c in CLASSES]
lines.append("INSERT INTO clazz (id, name, major_id, grade_year, counselor) VALUES (%s);" % "),(".join(rows))
lines.append("")
# 课程
lines.append("-- 课程")
rows = [", ".join(fmt(x) for x in c) for c in COURSES]
lines.append("INSERT INTO course (id, code, name, credit, hours, course_type, exam_type, college_id) "
             "VALUES (%s);" % "),(".join(rows))
lines.append("")
# 学期
lines.append("-- 学期")
rows = [", ".join(fmt(x) for x in s) for s in SEMESTERS]
lines.append("INSERT INTO semester (id, name, start_date, end_date, is_current) VALUES (%s);" % "),(".join(rows))
lines.append("")

# 用户：admin(id=1) + 教师(2..20) + 学生(21..)
user_rows = []
user_rows.append((1, "admin", HASH_ADMIN, "系统管理员", "ADMIN", None, None, None,
                  "2023-09-01 08:00:00"))
college_of_major = {m[0]: m[2] for m in MAJORS}
college_of_class = {}
major_of_class = {c[0]: c[2] for c in CLASSES}
for c in CLASSES:
    college_of_class[c[0]] = college_of_major[c[2]]

teacher_rows = []   # (id, user_id, teacher_no, title)
teacher_user_rows = []
for i, (tid, tno, tname, title, college) in enumerate(TEACHERS):
    uid = 2 + i
    teacher_user_rows.append((uid, tno, HASH_123456, tname, "TEACHER", college, None, None,
                              "2023-09-01 10:00:00"))
    teacher_rows.append((tid, uid, tno, title))

student_rows = []       # (id, user_id, student_no, clazz_id, gender, enroll_year)
student_user_rows = []
class_seq_of_major = {}
sid = 0
uid = 21
for (clazz_id, clazz_name, major_id, grade_year, counselor) in CLASSES:
    seq_in_major = class_seq_of_major.get(major_id, 0) + 1
    class_seq_of_major[major_id] = seq_in_major
    for i in range(1, STUDENTS_PER_CLASS + 1):
        sid += 1
        gender = "男" if i % 2 == 1 else "女"
        # 学号：年级 + 专业2位 + 班内序号2位 + 学生2位
        student_no = "%d%02d%02d%02d" % (grade_year, major_id, seq_in_major, i)
        r = rng_of("name", clazz_id, i)
        surname = SURNAMES[r.randrange(len(SURNAMES))]
        given = GIVEN_BY_GENDER[gender][r.randrange(len(GIVEN_BY_GENDER[gender]))]
        # 示例账号固定姓名：计科2301 第1名学霸李华、第2名偏科王芳
        if clazz_id == 1 and i == 1:
            name = "李华"
        elif clazz_id == 1 and i == 2:
            name = "王芳"
        else:
            name = surname + given
        student_user_rows.append((uid, student_no, HASH_123456, name, "STUDENT",
                                  college_of_class[clazz_id], None, None,
                                  "%d-09-05 09:00:00" % grade_year))
        student_rows.append((sid, uid, student_no, clazz_id, gender, grade_year))
        uid += 1

lines.append("-- 系统用户（1 管理员 + 19 教师 + 455 学生）")
all_user_rows = user_rows + teacher_user_rows + student_user_rows
for chunk in [all_user_rows[i:i + 200] for i in range(0, len(all_user_rows), 200)]:
    rows = [", ".join(fmt(v) for v in u) for u in chunk]
    lines.append("INSERT INTO sys_user (id, username, password, real_name, role, college_id, "
                 "phone, email, created_at) VALUES (%s);" % "),(".join(rows))
lines.append("")
lines.append("-- 教师档案")
rows = [", ".join(fmt(v) for v in t) for t in teacher_rows]
lines.append("INSERT INTO teacher (id, user_id, teacher_no, title) VALUES (%s);" % "),(".join(rows))
lines.append("")
lines.append("-- 学生档案")
for chunk in [student_rows[i:i + 200] for i in range(0, len(student_rows), 200)]:
    rows = [", ".join(fmt(v) for v in s) for s in chunk]
    lines.append("INSERT INTO student (id, user_id, student_no, clazz_id, gender, enroll_year) "
                 "VALUES (%s);" % "),(".join(rows))
lines.append("")

# 教学任务 + 成绩
students_of_class = {}
for s in student_rows:
    students_of_class.setdefault(s[3], []).append(s)
class_by_id = {c[0]: c for c in CLASSES}

teaching_id = 0
score_id = 0
teach_rows = []
score_rows_all = []
makeup_update_rows = []  # 补考/重修 UPDATE 语句（供已导入旧版数据的库增量升级）
score_updated = {SEM1: "2025-07-03 16:00:00", SEM2: "2026-01-12 15:30:00"}

for sem_id, plan in ((SEM1, PLAN_SEM1), (SEM2, PLAN_SEM2)):
    for clazz_id, items in plan.items():
        for item in items:
            if sem_id == SEM1:
                course_id, teacher_id, weights = item
                status = "PUBLISHED"
            else:
                course_id, teacher_id, weights, status = item
            teaching_id += 1
            wu, we, wf = weights
            teach_rows.append((teaching_id, course_id, teacher_id, clazz_id, sem_id, wu, we, wf, status))
            if status == "OPEN":
                continue
            fail_course = FAIL_SEM1.get(clazz_id) if sem_id == SEM1 else FAIL_SEM2.get(clazz_id)
            penalty = HARD.get(course_id, 0)
            teacher_r = rng_of("teacher", teacher_id)
            leniency = teacher_r.uniform(-3, 3)
            for stu in students_of_class[clazz_id]:
                sid_ = stu[0]
                seq = int(stu[2][-2:])  # 学生序号 = 学号末两位
                r = rng_of("score", sid_, course_id, sem_id)
                if seq == 1:
                    base = 88 + r.uniform(0, 10)
                elif seq == 2 and fail_course == course_id:
                    base = 42 + r.uniform(0, 8)
                else:
                    base = 40 + 55 * (r.uniform(0, 1) + r.uniform(0, 1)) / 2
                base = base + penalty + leniency
                base = min(99, max(25, base))
                u = round(min(100, max(0, base + r.uniform(-6, 6))), 1)
                e = round(min(100, max(0, base + r.uniform(-7, 7))), 1) if we > 0 else None
                f = round(min(100, max(0, base + r.uniform(-9, 9))), 1)
                total = round(wu * u + we * (e or 0) + wf * f, 1)
                # 补考/重修：正考不及格的学生参加补考，补考仍不及格的部分学生重修
                makeup = None
                retake = None
                if total < 60:
                    m = rng_of("makeup", sid_, course_id, sem_id)
                    if seq == 2 and fail_course == course_id:
                        # 偏科生：补考仍不及格，重修通过（演示补考/重修完整链路）
                        makeup = round(40 + m.uniform(0, 12), 1)
                        retake = round(min(90, 70 + m.uniform(0, 20)), 1)
                    else:
                        makeup = round(min(100, max(0, total + 15 + m.uniform(0, 22))), 1)
                        if makeup < 60:
                            rt = rng_of("retake", sid_, course_id, sem_id)
                            if rt.uniform(0, 1) < 0.75:
                                retake = round(min(98, max(45, 55 + rt.uniform(0, 38))), 1)
                score_id += 1
                score_rows_all.append((score_id, teaching_id, sid_, u, e, f, total,
                                       makeup, retake, score_updated[sem_id]))
                if makeup is not None or retake is not None:
                    makeup_update_rows.append(
                        "UPDATE score SET makeup_score=%s, retake_score=%s "
                        "WHERE teaching_id=%d AND student_id=%d;" % (fmt(makeup), fmt(retake),
                                                                     teaching_id, sid_))

lines.append("-- 教学任务（开课记录）")
for chunk in [teach_rows[i:i + 200] for i in range(0, len(teach_rows), 200)]:
    rows = [", ".join(fmt(v) for v in t) for t in chunk]
    lines.append("INSERT INTO teaching (id, course_id, teacher_id, clazz_id, semester_id, "
                 "usual_weight, exp_weight, final_weight, status) VALUES (%s);" % "),(".join(rows))
lines.append("")
lines.append("-- 成绩记录")
for chunk in [score_rows_all[i:i + 300] for i in range(0, len(score_rows_all), 300)]:
    rows = [", ".join(fmt(v) for v in s) for s in chunk]
    lines.append("INSERT INTO score (id, teaching_id, student_id, usual_score, exp_score, "
                 "final_score, total_score, makeup_score, retake_score, updated_at) "
                 "VALUES (%s);" % "),(".join(rows))
lines.append("")

sql = "\n".join(lines)
out_path = os.path.join(BASE, "sql", "02_data.sql")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(sql)
print("生成完成:", out_path)
print("用户数:", len(all_user_rows), " 学生:", len(student_rows), " 教师:", len(teacher_rows))

# 增量升级脚本：已按旧版 schema 导入数据的库，先 ALTER 加列再执行本脚本回填补考/重修成绩
upgrade = ["-- 补考/重修成绩回填脚本（适用于已导入 02_data.sql 旧版数据的库）",
           "-- 使用前提：已执行 ALTER TABLE score ADD makeup_score DECIMAL(5,1), ADD retake_score DECIMAL(5,1);",
           ""] + makeup_update_rows + [""]
upgrade_path = os.path.join(BASE, "sql", "03_makeup_update.sql")
with open(upgrade_path, "w", encoding="utf-8") as f:
    f.write("\n".join(upgrade))
print("升级脚本:", upgrade_path, " UPDATE 条数:", len(makeup_update_rows))
print("教学任务:", len(teach_rows), " 成绩:", len(score_rows_all))
