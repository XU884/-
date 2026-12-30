package com.jxust.grade.dto;

import java.util.List;

/**
 * 批量成绩保存请求
 */
public record ScoreSaveRequest(List<ScoreItemRequest> scores) {
}
