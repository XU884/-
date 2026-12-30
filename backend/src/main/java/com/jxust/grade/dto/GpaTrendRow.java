package com.jxust.grade.dto;

import java.math.BigDecimal;

/**
 * 各学期绩点趋势
 */
public record GpaTrendRow(String semesterName, BigDecimal gpa, BigDecimal credit) {
}
