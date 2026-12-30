package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 单条成绩录入项
 */
public record ScoreItemRequest(
        Long studentId,
        BigDecimal usualScore,
        BigDecimal expScore,
        BigDecimal finalScore) {
}
