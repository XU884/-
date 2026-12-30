-- ============================================================
-- 大学成绩管理系统 数据库建表脚本（MySQL 8 / H2 MySQL 模式通用）
-- ============================================================
DROP TABLE IF EXISTS score;
DROP TABLE IF EXISTS teaching;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS teacher;
DROP TABLE IF EXISTS semester;
DROP TABLE IF EXISTS course;
DROP TABLE IF EXISTS clazz;
DROP TABLE IF EXISTS major;
DROP TABLE IF EXISTS college;
DROP TABLE IF EXISTS sys_user;

-- 学院表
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

-- 系统用户表（管理员/教师/学生）
CREATE TABLE sys_user (
  id BIGINT NOT NULL AUTO_INCREMENT,
  username VARCHAR(64) NOT NULL,
  password VARCHAR(100) NOT NULL,
  real_name VARCHAR(64) NOT NULL,
  role VARCHAR(16) NOT NULL,
  college_id BIGINT,
  phone VARCHAR(20),
  email VARCHAR(64),
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  CONSTRAINT uk_user_username UNIQUE (username)
);

-- 教师档案表
CREATE TABLE teacher (
  id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  teacher_no VARCHAR(32) NOT NULL,
  title VARCHAR(32),
  PRIMARY KEY (id),
  CONSTRAINT uk_teacher_no UNIQUE (teacher_no),
  CONSTRAINT uk_teacher_user UNIQUE (user_id)
);

-- 学生档案表
CREATE TABLE student (
  id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  student_no VARCHAR(32) NOT NULL,
  clazz_id BIGINT NOT NULL,
  gender VARCHAR(8),
  enroll_year INT NOT NULL,
  PRIMARY KEY (id),
  CONSTRAINT uk_student_no UNIQUE (student_no),
  CONSTRAINT uk_student_user UNIQUE (user_id)
);

-- 课程表
CREATE TABLE course (
  id BIGINT NOT NULL AUTO_INCREMENT,
  code VARCHAR(32) NOT NULL,
  name VARCHAR(64) NOT NULL,
  credit DECIMAL(4,1) NOT NULL,
  hours INT NOT NULL,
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
  start_date DATE,
  end_date DATE,
  is_current BOOLEAN NOT NULL DEFAULT FALSE,
  PRIMARY KEY (id),
  CONSTRAINT uk_semester_name UNIQUE (name)
);

-- 教学任务（开课）表：某学期某教师给某班级讲授某课程
CREATE TABLE teaching (
  id BIGINT NOT NULL AUTO_INCREMENT,
  course_id BIGINT NOT NULL,
  teacher_id BIGINT NOT NULL,
  clazz_id BIGINT NOT NULL,
  semester_id BIGINT NOT NULL,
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
  teaching_id BIGINT NOT NULL,
  student_id BIGINT NOT NULL,
  usual_score DECIMAL(5,1),
  exp_score DECIMAL(5,1),
  final_score DECIMAL(5,1),
  total_score DECIMAL(5,1),
  makeup_score DECIMAL(5,1),
  retake_score DECIMAL(5,1),
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  CONSTRAINT uk_score UNIQUE (teaching_id, student_id)
);
