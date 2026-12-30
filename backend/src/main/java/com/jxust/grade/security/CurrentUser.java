package com.jxust.grade.security;

import com.jxust.grade.common.BizException;
import com.jxust.grade.entity.User;
import org.springframework.security.core.context.SecurityContextHolder;

/**
 * 获取当前登录用户
 */
public final class CurrentUser {

    private CurrentUser() {
    }

    public static User get() {
        Object principal = SecurityContextHolder.getContext().getAuthentication().getPrincipal();
        if (principal instanceof User user) {
            return user;
        }
        throw new BizException("未登录或登录已过期");
    }
}
