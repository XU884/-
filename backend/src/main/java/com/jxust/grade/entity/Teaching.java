package com.jxust.grade.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 开课记录（教学任务）：某学期某教师给某班级讲授某课程
 */
@Data
@NoArgsConstructor
@Entity
@Table(name = "teaching")
public class Teaching {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "course_id", nullable = false)
    private Long courseId;

    @Column(name = "teacher_id", nullable = false)
    private Long teacherId;

    @Column(name = "clazz_id", nullable = false)
    private Long clazzId;

    @Column(name = "semester_id", nullable = false)
    private Long semesterId;

    /** 平时成绩权重，默认 20% */
    @Column(name = "usual_weight", nullable = false, precision = 3, scale = 2)
    private BigDecimal usualWeight = new BigDecimal("0.20");

    /** 实验成绩权重，默认 20% */
    @Column(name = "exp_weight", nullable = false, precision = 3, scale = 2)
    private BigDecimal expWeight = new BigDecimal("0.20");

    /** 期末成绩权重，默认 60% */
    @Column(name = "final_weight", nullable = false, precision = 3, scale = 2)
    private BigDecimal finalWeight = new BigDecimal("0.60");

    /** 状态：OPEN-录入中，SUBMITTED-已提交，PUBLISHED-已发布（学生可见） */
    @Column(nullable = false, length = 16)
    private String status = "OPEN";
}
