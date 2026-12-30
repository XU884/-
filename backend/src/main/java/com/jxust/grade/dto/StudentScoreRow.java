package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 学生成绩视图行
 */
public record StudentScoreRow(
        Long teachingId,
        String semesterName,
        String courseCode,
        String courseName,
        BigDecimal credit,
        String courseType,
        String examType,
        BigDecimal usualScore,
        BigDecimal expScore,
        BigDecimal finalScore,
        BigDecimal totalScore,
        BigDecimal makeupScore,
        BigDecimal retakeScore,
        BigDecimal point,
        String remark) {
}
