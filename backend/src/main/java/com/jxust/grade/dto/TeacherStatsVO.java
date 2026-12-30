package com.jxust.grade.dto;

import java.math.BigDecimal;
import java.util.List;

/**
 * 教学班成绩统计
 */
public record TeacherStatsVO(
        BigDecimal avg,
        BigDecimal max,
        BigDecimal min,
        BigDecimal passRate,
        BigDecimal excellentRate,
        int scoreCount,
        int studentCount,
        List<RangeCount> distribution) {

    public record RangeCount(String range, int count) {
    }
}
