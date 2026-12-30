package com.jxust.grade.dto;

import java.math.BigDecimal;
import java.util.List;

/**
 * 学生成绩查询结果（含绩点汇总）
 */
public record StudentScoreResult(
        List<StudentScoreRow> rows,
        BigDecimal semesterGpa,
        BigDecimal totalGpa,
        BigDecimal semesterCredit,
        BigDecimal totalCredit,
        BigDecimal earnedCredit,
        int publishedCount,
        int failedCount) {
}
