package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 学生课表行
 */
public record ScheduleRow(
        String courseCode,
        String courseName,
        String teacherName,
        String teacherTitle,
        BigDecimal credit,
        Integer hours,
        String courseType,
        String examType,
        String clazzName,
        String semesterName) {
}
