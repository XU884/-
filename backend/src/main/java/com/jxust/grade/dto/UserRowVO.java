package com.jxust.grade.dto;

/**
 * 管理员用户列表行
 */
public record UserRowVO(
        Long id,
        String username,
        String realName,
        String role,
        Long collegeId,
        String collegeName,
        String phone,
        String email,
        Boolean enabled,
        String studentNo,
        String clazzName,
        String teacherNo,
        String title,
        String gender,
        String createdAt) {
}
