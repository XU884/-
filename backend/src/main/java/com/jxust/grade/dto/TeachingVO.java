package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 教学任务视图（含课程/班级/学期/教师关联信息）
 */
public record TeachingVO(
        Long id,
        Long courseId,
        String courseCode,
        String courseName,
        BigDecimal credit,
        String courseType,
        String examType,
        Long teacherId,
        String teacherNo,
        String teacherName,
        String teacherTitle,
        Long clazzId,
        String clazzName,
        Long semesterId,
        String semesterName,
        BigDecimal usualWeight,
        BigDecimal expWeight,
        BigDecimal finalWeight,
        String status,
        int studentCount,
        int scoreCount) {
}
