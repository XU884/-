package com.jxust.grade.controller;

import com.jxust.grade.common.Result;
import com.jxust.grade.dto.AdminScoreRow;
import com.jxust.grade.dto.PageVO;
import com.jxust.grade.service.ScoreService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * 管理员成绩总览
 */
@RestController
@RequestMapping("/api/admin/scores")
@RequiredArgsConstructor
public class AdminScoreController {

    private final ScoreService scoreService;

    @GetMapping
    public Result<PageVO<AdminScoreRow>> browse(@RequestParam(required = false) Long semesterId,
                                                @RequestParam(required = false) Long clazzId,
                                                @RequestParam(required = false) Long courseId,
                                                @RequestParam(required = false) Long collegeId,
                                                @RequestParam(required = false) String keyword,
                                                @RequestParam(defaultValue = "1") int page,
                                                @RequestParam(defaultValue = "10") int size) {
        return Result.ok(scoreService.browse(semesterId, clazzId, courseId, collegeId, keyword, page, size));
    }
}
