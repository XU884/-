package com.jxust.grade.dto;

import java.math.BigDecimal;
import java.util.List;

/**
 * 管理员仪表盘统计
 */
public record DashboardStats(
        long studentCount,
        long teacherCount,
        long courseCount,
        long clazzCount,
        long teachingCount,
        long scoreCount,
        List<NameCount> collegeDist,
        List<RangeCount> scoreDist,
        BigDecimal avgScore) {

    public record NameCount(String name, long count) {
    }

    public record RangeCount(String range, long count) {
    }
}
