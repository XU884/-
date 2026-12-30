package com.jxust.grade.controller;

import com.jxust.grade.common.Result;
import com.jxust.grade.dto.EnabledRequest;
import com.jxust.grade.dto.PageVO;
import com.jxust.grade.dto.UserRowVO;
import com.jxust.grade.dto.UserSaveRequest;
import com.jxust.grade.service.UserManageService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * 管理员用户管理
 */
@RestController
@RequestMapping("/api/admin/users")
@RequiredArgsConstructor
public class AdminUserController {

    private final UserManageService userManageService;

    @GetMapping
    public Result<PageVO<UserRowVO>> page(@RequestParam(required = false) String role,
                                          @RequestParam(required = false) String keyword,
                                          @RequestParam(defaultValue = "1") int page,
                                          @RequestParam(defaultValue = "10") int size) {
        return Result.ok(userManageService.page(role, keyword, page, size));
    }

    @PostMapping
    public Result<Void> create(@RequestBody UserSaveRequest request) {
        userManageService.create(request);
        return Result.ok();
    }

    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @RequestBody UserSaveRequest request) {
        userManageService.update(id, request);
        return Result.ok();
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        userManageService.delete(id);
        return Result.ok();
    }

    @PostMapping("/{id}/reset-password")
    public Result<Void> resetPassword(@PathVariable Long id) {
        userManageService.resetPassword(id);
        return Result.ok();
    }

    @PutMapping("/{id}/enabled")
    public Result<Void> setEnabled(@PathVariable Long id, @RequestBody EnabledRequest request) {
        userManageService.setEnabled(id, request.enabled());
        return Result.ok();
    }
}
