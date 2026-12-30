package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 成绩录入页的行数据：班级学生 + 已录入的成绩
 */
public record ScoreEntryRow(
        Long studentId,
        String studentNo,
        String name,
        String gender,
        BigDecimal usualScore,
        BigDecimal expScore,
        BigDecimal finalScore,
        BigDecimal totalScore,
        BigDecimal makeupScore,
        BigDecimal retakeScore) {
}
