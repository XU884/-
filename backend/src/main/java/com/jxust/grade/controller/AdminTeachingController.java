package com.jxust.grade.controller;

import com.jxust.grade.common.Result;
import com.jxust.grade.dto.TeachingSaveRequest;
import com.jxust.grade.dto.TeachingVO;
import com.jxust.grade.service.TeachingService;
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

import java.util.List;

/**
 * 管理员教学任务（开课）管理
 */
@RestController
@RequestMapping("/api/admin/teachings")
@RequiredArgsConstructor
public class AdminTeachingController {

    private final TeachingService teachingService;

    @GetMapping
    public Result<List<TeachingVO>> list(@RequestParam(required = false) Long semesterId,
                                         @RequestParam(required = false) Long courseId) {
        return Result.ok(teachingService.list(semesterId, courseId));
    }

    @PostMapping
    public Result<Void> create(@RequestBody TeachingSaveRequest request) {
        teachingService.create(request);
        return Result.ok();
    }

    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @RequestBody TeachingSaveRequest request) {
        teachingService.update(id, request);
        return Result.ok();
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        teachingService.delete(id);
        return Result.ok();
    }
}
