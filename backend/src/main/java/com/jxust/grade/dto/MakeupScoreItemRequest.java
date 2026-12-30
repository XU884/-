package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 单条补考/重修成绩录入项
 */
public record MakeupScoreItemRequest(
        Long studentId,
        BigDecimal makeupScore,
        BigDecimal retakeScore) {
}
