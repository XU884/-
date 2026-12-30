package com.jxust.grade.dto;

/**
 * 管理员创建/编辑用户请求（学生/教师/管理员共用，按角色使用不同字段）
 */
public record UserSaveRequest(
        String username,
        String password,
        String realName,
        String role,
        Long collegeId,
        String phone,
        String email,
        String studentNo,
        Long clazzId,
        String gender,
        String teacherNo,
        String title) {
}
