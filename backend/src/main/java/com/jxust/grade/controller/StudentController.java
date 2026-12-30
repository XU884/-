package com.jxust.grade.controller;

import com.jxust.grade.common.Result;
import com.jxust.grade.dto.GpaTrendRow;
import com.jxust.grade.dto.ScheduleRow;
import com.jxust.grade.dto.StudentScoreResult;
import com.jxust.grade.service.ScoreService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 学生端接口：我的成绩 / 绩点趋势 / 我的课表
 */
@RestController
@RequestMapping("/api/student")
@RequiredArgsConstructor
public class StudentController {

    private final ScoreService scoreService;

    @GetMapping("/scores")
    public Result<StudentScoreResult> myScores(@RequestParam(required = false) Long semesterId) {
        return Result.ok(scoreService.myScores(semesterId));
    }

    @GetMapping("/gpa")
    public Result<List<GpaTrendRow>> gpaTrend() {
        return Result.ok(scoreService.gpaTrend());
    }

    @GetMapping("/schedule")
    public Result<List<ScheduleRow>> mySchedule(@RequestParam(required = false) Long semesterId) {
        return Result.ok(scoreService.mySchedule(semesterId));
    }
}
