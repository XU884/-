package com.jxust.grade.dto;

import java.util.List;

/**
 * 批量补考/重修成绩保存请求
 */
public record MakeupScoreSaveRequest(List<MakeupScoreItemRequest> scores) {
}
