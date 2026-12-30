package com.jxust.grade.dto;

/**
 * 登录用户的完整信息
 */
public record UserInfo(
        Long id,
        String username,
        String realName,
        String role,
        Long collegeId,
        String collegeName,
        String studentNo,
        String clazzName,
        String teacherNo,
        String title,
        String gender,
        String phone,
        String email) {
}
