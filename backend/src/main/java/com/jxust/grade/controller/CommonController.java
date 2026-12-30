package com.jxust.grade.controller;

import com.jxust.grade.common.Result;
import com.jxust.grade.dto.TeacherOption;
import com.jxust.grade.entity.Clazz;
import com.jxust.grade.entity.College;
import com.jxust.grade.entity.Course;
import com.jxust.grade.entity.Major;
import com.jxust.grade.entity.Semester;
import com.jxust.grade.entity.Teacher;
import com.jxust.grade.entity.User;
import com.jxust.grade.repo.ClazzRepository;
import com.jxust.grade.repo.CollegeRepository;
import com.jxust.grade.repo.CourseRepository;
import com.jxust.grade.repo.MajorRepository;
import com.jxust.grade.repo.SemesterRepository;
import com.jxust.grade.repo.TeacherRepository;
import com.jxust.grade.repo.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 公共基础数据接口：学期/学院/专业/班级/课程/教师选项
 */
@RestController
@RequestMapping("/api/common")
@RequiredArgsConstructor
public class CommonController {

    private final SemesterRepository semesterRepository;
    private final CollegeRepository collegeRepository;
    private final MajorRepository majorRepository;
    private final ClazzRepository clazzRepository;
    private final CourseRepository courseRepository;
    private final TeacherRepository teacherRepository;
    private final UserRepository userRepository;

    @GetMapping("/semesters")
    public Result<List<Semester>> semesters() {
        return Result.ok(semesterRepository.findAllByOrderByIdAsc());
    }

    @GetMapping("/colleges")
    public Result<List<College>> colleges() {
        return Result.ok(collegeRepository.findAllByOrderByIdAsc());
    }

    @GetMapping("/majors")
    public Result<List<Major>> majors(@RequestParam(required = false) Long collegeId) {
        return Result.ok(collegeId == null ? majorRepository.findAllByOrderByIdAsc()
                : majorRepository.findByCollegeIdOrderByIdAsc(collegeId));
    }

    @GetMapping("/classes")
    public Result<List<Clazz>> classes(@RequestParam(required = false) Long majorId) {
        return Result.ok(majorId == null ? clazzRepository.findAllByOrderByIdAsc()
                : clazzRepository.findByMajorIdOrderByIdAsc(majorId));
    }

    @GetMapping("/courses")
    public Result<List<Course>> courses(@RequestParam(required = false) Long collegeId) {
        return Result.ok(collegeId == null ? courseRepository.findAllByOrderByCodeAsc()
                : courseRepository.findByCollegeIdOrderByCodeAsc(collegeId));
    }

    @GetMapping("/teachers")
    public Result<List<TeacherOption>> teachers() {
        List<Teacher> teachers = teacherRepository.findAll();
        List<Long> userIds = teachers.stream().map(Teacher::getUserId).toList();
        Map<Long, User> userMap = userRepository.findByIdIn(userIds).stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));
        Map<Long, College> collegeMap = collegeRepository.findAll().stream()
                .collect(Collectors.toMap(College::getId, Function.identity()));
        List<TeacherOption> options = teachers.stream().map(t -> {
            User u = userMap.get(t.getUserId());
            College c = u == null || u.getCollegeId() == null ? null : collegeMap.get(u.getCollegeId());
            return new TeacherOption(t.getId(), t.getTeacherNo(),
                    u == null ? "" : u.getRealName(), t.getTitle(),
                    c == null ? "" : c.getName());
        }).toList();
        return Result.ok(options);
    }
}
