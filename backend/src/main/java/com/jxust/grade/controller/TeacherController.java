package com.jxust.grade.controller;

import com.jxust.grade.common.Result;
import com.jxust.grade.dto.MakeupScoreSaveRequest;
import com.jxust.grade.dto.ScoreEntryRow;
import com.jxust.grade.dto.ScoreSaveRequest;
import com.jxust.grade.dto.StatusRequest;
import com.jxust.grade.dto.TeacherStatsVO;
import com.jxust.grade.dto.TeachingVO;
import com.jxust.grade.service.ScoreService;
import com.jxust.grade.service.TeachingService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 教师端接口：我的课程 / 成绩录入 / 发布 / 统计
 */
@RestController
@RequestMapping("/api/teacher")
@RequiredArgsConstructor
public class TeacherController {

    private final TeachingService teachingService;
    private final ScoreService scoreService;

    @GetMapping("/teachings")
    public Result<List<TeachingVO>> myTeachings() {
        return Result.ok(teachingService.myTeachings());
    }

    @GetMapping("/teachings/{id}/scores")
    public Result<List<ScoreEntryRow>> entryRows(@PathVariable Long id) {
        return Result.ok(scoreService.entryRows(id));
    }

    @PutMapping("/teachings/{id}/scores")
    public Result<Void> saveScores(@PathVariable Long id, @RequestBody ScoreSaveRequest request) {
        scoreService.saveScores(id, request);
        return Result.ok();
    }

    @PutMapping("/teachings/{id}/status")
    public Result<Void> changeStatus(@PathVariable Long id, @Valid @RequestBody StatusRequest request) {
        scoreService.changeStatus(id, request);
        return Result.ok();
    }

    @PutMapping("/teachings/{id}/makeup-scores")
    public Result<Void> saveMakeupScores(@PathVariable Long id, @RequestBody MakeupScoreSaveRequest request) {
        scoreService.saveMakeupScores(id, request);
        return Result.ok();
    }

    @GetMapping("/teachings/{id}/stats")
    public Result<TeacherStatsVO> stats(@PathVariable Long id) {
        return Result.ok(scoreService.stats(id));
    }
}
