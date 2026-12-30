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
 * 课程
 */
@Data
@NoArgsConstructor
@Entity
@Table(name = "course")
public class Course {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 32)
    private String code;

    @Column(nullable = false, length = 64)
    private String name;

    /** 学分 */
    @Column(nullable = false, precision = 4, scale = 1)
    private BigDecimal credit;

    /** 学时 */
    @Column(nullable = false)
    private Integer hours;

    /** 课程性质：必修 / 选修 / 公共 */
    @Column(name = "course_type", nullable = false, length = 16)
    private String courseType = "必修";

    /** 考核方式：考试 / 考查 */
    @Column(name = "exam_type", nullable = false, length = 8)
    private String examType = "考试";

    /** 开课学院 */
    @Column(name = "college_id", nullable = false)
    private Long collegeId;
}
