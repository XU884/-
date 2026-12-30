package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 管理员成绩总览行
 */
public record AdminScoreRow(
        Long id,
        String studentNo,
        String studentName,
        String clazzName,
        String courseCode,
        String courseName,
        String semesterName,
        BigDecimal usualScore,
        BigDecimal expScore,
        BigDecimal finalScore,
        BigDecimal totalScore,
        String status) {
}
