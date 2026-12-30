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
import java.time.LocalDateTime;

/**
 * 成绩记录（平时 / 实验 / 期末 / 总评）
 */
@Data
@NoArgsConstructor
@Entity
@Table(name = "score")
public class Score {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "teaching_id", nullable = false)
    private Long teachingId;

    @Column(name = "student_id", nullable = false)
    private Long studentId;

    @Column(name = "usual_score", precision = 5, scale = 1)
    private BigDecimal usualScore;

    @Column(name = "exp_score", precision = 5, scale = 1)
    private BigDecimal expScore;

    @Column(name = "final_score", precision = 5, scale = 1)
    private BigDecimal finalScore;

    @Column(name = "total_score", precision = 5, scale = 1)
    private BigDecimal totalScore;

    /** 补考成绩（正考不及格后参加补考，及格按 60 分记载） */
    @Column(name = "makeup_score", precision = 5, scale = 1)
    private BigDecimal makeupScore;

    /** 重修成绩（补考仍不及格后重修，按实际分数记载） */
    @Column(name = "retake_score", precision = 5, scale = 1)
    private BigDecimal retakeScore;

    @Column(name = "updated_at")
    private LocalDateTime updatedAt;
}
