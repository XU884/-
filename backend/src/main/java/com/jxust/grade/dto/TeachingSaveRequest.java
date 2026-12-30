package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 创建/编辑教学任务请求
 */
public record TeachingSaveRequest(
        Long courseId,
        Long teacherId,
        Long clazzId,
        Long semesterId,
        BigDecimal usualWeight,
        BigDecimal expWeight,
        BigDecimal finalWeight) {
}
