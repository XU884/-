package com.jxust.grade.dto;

import java.util.List;

/**
 * 分页结果
 */
public record PageVO<T>(long total, List<T> rows) {
}
